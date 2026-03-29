import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface Card {
  suit: 'hearts' | 'diamonds' | 'clubs' | 'spades'
  suitSymbol: '♥' | '♦' | '♣' | '♠'
  color: 'red' | 'black'
  rank: string
  value: number
  id: string
}

export interface Player {
  id: number
  name: string
  isHuman: boolean
  handCards: Card[]
  warnings: number
  isOut: boolean
}

export type GamePhase = 'waiting' | 'target' | 'play' | 'show' | 'blame' | 'respond' | 'resolve' | 'end'

export const useGameStore = defineStore('game', () => {
  const deck = ref<Card[]>([])
  const players = ref<Player[]>([])
  const currentRound = ref(1)
  const targetCard = ref<Card | null>(null)
  const targetColor = ref<'red' | 'black' | null>(null)
  const phase = ref<GamePhase>('waiting')
  const playedCards = ref<{ playerId: number; card: Card; score: number }[]>([])
  const blameVictim = ref<Player | null>(null)
  const blameTarget = ref<Player | null>(null)
  const selectedCardIndex = ref<number | null>(null)

  const SUITS = [
    { name: 'hearts', symbol: '♥', color: 'red' },
    { name: 'diamonds', symbol: '♦', color: 'red' },
    { name: 'clubs', symbol: '♣', color: 'black' },
    { name: 'spades', symbol: '♠', color: 'black' }
  ] as const

  const RANKS = [
    { name: 'A', value: 1 },
    { name: '2', value: 2 },
    { name: '3', value: 3 },
    { name: '4', value: 4 },
    { name: '5', value: 5 },
    { name: '6', value: 6 },
    { name: '7', value: 7 },
    { name: '8', value: 8 },
    { name: '9', value: 9 },
    { name: '10', value: 10 },
    { name: 'J', value: 11 },
    { name: 'Q', value: 12 },
    { name: 'K', value: 13 }
  ] as const

  const AI_NAMES = ['张三', '李四', '王五', '赵六', '钱七']

  function createDeck(): Card[] {
    const newDeck: Card[] = []
    for (const suit of SUITS) {
      for (const rank of RANKS) {
        newDeck.push({
          suit: suit.name,
          suitSymbol: suit.symbol,
          color: suit.color,
          rank: rank.name,
          value: rank.value,
          id: `${suit.name}-${rank.name}`
        })
      }
    }
    return newDeck
  }

  function shuffleDeck(deckToShuffle: Card[]): Card[] {
    const shuffled = [...deckToShuffle]
    for (let i = shuffled.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1))
      ;[shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]]
    }
    return shuffled
  }

  function createPlayers(count: number): Player[] {
    const newPlayers: Player[] = []
    newPlayers.push({
      id: 0,
      name: '你',
      isHuman: true,
      handCards: [],
      warnings: 0,
      isOut: false
    })
    for (let i = 1; i < count; i++) {
      newPlayers.push({
        id: i,
        name: AI_NAMES[i - 1],
        isHuman: false,
        handCards: [],
        warnings: 0,
        isOut: false
      })
    }
    return newPlayers
  }

  function dealCards() {
    for (const player of players.value) {
      if (!player.isOut) {
        while (player.handCards.length < 5 && deck.value.length > 0) {
          player.handCards.push(deck.value.pop()!)
        }
      }
    }
  }

  function calculateCardScore(card: Card, targetCol: 'red' | 'black'): number {
    const isRedSuit = card.color === 'red'
    const isBlackSuit = card.color === 'black'
    
    let multiplier = 1
    if (targetCol === 'red') {
      multiplier = isRedSuit ? 2 : 1
    } else {
      multiplier = isBlackSuit ? 2 : 1
    }
    
    return card.value * multiplier
  }

  function initGame(playerCount: number) {
    deck.value = shuffleDeck(createDeck())
    players.value = createPlayers(playerCount)
    currentRound.value = 1
    phase.value = 'target'
    playedCards.value = []
    blameVictim.value = null
    blameTarget.value = null
    selectedCardIndex.value = null
    targetCard.value = null
    targetColor.value = null
    
    dealCards()
  }

  function setTargetCard() {
    targetCard.value = deck.value.pop()!
    targetColor.value = targetCard.value.color
  }

  function selectCard(index: number) {
    selectedCardIndex.value = index
  }

  function playHumanCard() {
    if (selectedCardIndex.value === null) return
    
    const card = players.value[0].handCards.splice(selectedCardIndex.value, 1)[0]
    playedCards.value.push({
      playerId: 0,
      card,
      score: calculateCardScore(card, targetColor.value!)
    })
    
    selectedCardIndex.value = null
  }

  function aiSelectCard(player: Player): number {
    const cards = player.handCards
    const scores = cards.map((card, index) => ({
      index,
      score: calculateCardScore(card, targetColor.value!)
    }))
    
    scores.sort((a, b) => a.score - b.score)
    
    const isLeading = player.warnings === 0
    if (isLeading && Math.random() > 0.3) {
      return scores[0].index
    } else {
      const mid = Math.floor(scores.length / 2)
      return scores[mid].index
    }
  }

  function aiPlayCards() {
    for (let i = 1; i < players.value.length; i++) {
      const player = players.value[i]
      if (player.isOut) continue
      
      const cardIndex = aiSelectCard(player)
      const card = player.handCards.splice(cardIndex, 1)[0]
      playedCards.value.push({
        playerId: player.id,
        card,
        score: calculateCardScore(card, targetColor.value!)
      })
    }
  }

  function getLoser() {
    const sorted = [...playedCards.value].sort((a, b) => a.score - b.score)
    return players.value.find(p => p.id === sorted[0].playerId)!
  }

  function checkEliminations() {
    for (const player of players.value) {
      if (player.warnings >= 2 && !player.isOut) {
        player.isOut = true
        player.handCards = []
      }
    }
  }

  function checkWinner() {
    const remaining = players.value.filter(p => !p.isOut)
    return remaining.length === 1 ? remaining[0] : null
  }

  function nextRound() {
    currentRound.value++
    dealCards()
    
    if (deck.value.length < 10) {
      deck.value = shuffleDeck(createDeck())
    }
    
    phase.value = 'target'
    playedCards.value = []
    blameVictim.value = null
    blameTarget.value = null
    selectedCardIndex.value = null
  }

  return {
    deck,
    players,
    currentRound,
    targetCard,
    targetColor,
    phase,
    playedCards,
    blameVictim,
    blameTarget,
    selectedCardIndex,
    initGame,
    setTargetCard,
    selectCard,
    playHumanCard,
    aiPlayCards,
    getLoser,
    checkEliminations,
    checkWinner,
    nextRound,
    calculateCardScore
  }
})
