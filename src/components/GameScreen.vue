<template>
  <div class="game-screen">
    <div class="game-info">
      <div class="round-info">
        <span>第 {{ gameStore.currentRound }} 回合</span>
      </div>
      <div class="target-card" v-if="gameStore.targetCard">
        <span class="target-label">目标：</span>
        <PlayingCard :card="gameStore.targetCard" />
      </div>
    </div>

    <div v-if="showPlayedCards" class="played-cards-area">
      <div class="played-cards-title">本回合出牌</div>
      <div class="played-cards">
        <div v-for="played in gameStore.playedCards" :key="played.playerId" class="played-card-item">
          <div class="player-name">{{ getPlayerName(played.playerId) }}</div>
          <PlayingCard :card="played.card" />
          <div class="score">{{ played.score }}分</div>
        </div>
      </div>
    </div>

    <div class="players-area">
      <PlayerPanel
        v-for="player in gameStore.players"
        :key="player.id"
        :player="player"
        :selected-card-index="gameStore.selectedCardIndex"
        :can-select="canSelectCard"
        @select-card="handleSelectCard"
      />
    </div>

    <div class="action-area">
      <div class="action-message">{{ actionMessage }}</div>
      <div class="action-buttons">
        <el-button
          v-for="btn in actionButtons"
          :key="btn.text"
          :type="btn.type"
          @click="btn.action"
        >
          {{ btn.text }}
        </el-button>
      </div>
      <div v-if="showBlameTargets" class="blame-targets">
        <div
          v-for="target in blameTargets"
          :key="target.id"
          class="blame-target"
          @click="handleBlame(target)"
        >
          {{ target.name }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { ElButton } from 'element-plus'
import PlayingCard from './PlayingCard.vue'
import PlayerPanel from './PlayerPanel.vue'
import { useGameStore, type Player } from '../stores/game'

const gameStore = useGameStore()

const actionMessage = ref('等待游戏开始...')
const actionButtons = ref<{ text: string; type: 'primary' | 'default'; action: () => void }[]>([])
const showBlameTargets = ref(false)
const blameTargets = ref<Player[]>([])

const showPlayedCards = computed(() => 
  gameStore.phase === 'show' || gameStore.phase === 'blame'
)

const canSelectCard = computed(() => 
  gameStore.phase === 'play' && !gameStore.players[0].isOut === false
)

function getPlayerName(playerId: number) {
  return gameStore.players.find(p => p.id === playerId)?.name || ''
}

function handleSelectCard(index: number) {
  if (!canSelectCard.value) return
  gameStore.selectCard(index)
  updateActionsForPlayPhase()
}

function updateActionsForPlayPhase() {
  if (gameStore.selectedCardIndex !== null) {
    actionMessage.value = '确认出这张牌？'
    actionButtons.value = [
      {
        text: '取消',
        type: 'default',
        action: () => {
          gameStore.selectCard(-1 as any)
          actionMessage.value = '请选择一张牌出牌'
          actionButtons.value = []
        }
      },
      {
        text: '确认',
        type: 'primary',
        action: () => {
          gameStore.playHumanCard()
          proceedAfterHumanPlay()
        }
      }
    ]
  } else {
    actionMessage.value = '请选择一张牌出牌'
    actionButtons.value = []
  }
}

function proceedAfterHumanPlay() {
  showBlameTargets.value = false
  gameStore.aiPlayCards()
  gameStore.phase = 'show'
  actionMessage.value = '所有人都出完牌了...'
  actionButtons.value = [
    {
      text: '查看结果',
      type: 'primary',
      action: () => resolvePlayPhase()
    }
  ]
}

function resolvePlayPhase() {
  const loser = gameStore.getLoser()
  gameStore.blameVictim = loser
  startBlamePhase()
}

function startBlamePhase() {
  gameStore.phase = 'blame'
  showBlameTargets.value = false
  
  if (gameStore.blameVictim!.isHuman) {
    const targets = gameStore.players.filter(p => !p.isOut && p.id !== gameStore.blameVictim!.id)
    actionMessage.value = `${gameStore.blameVictim!.name} 背锅了！请选择一个人甩锅`
    actionButtons.value = []
    blameTargets.value = targets
    showBlameTargets.value = true
  } else {
    actionMessage.value = `${gameStore.blameVictim!.name} 背锅了！正在选择甩锅对象...`
    actionButtons.value = [
      {
        text: '继续',
        type: 'primary',
        action: () => {
          const targets = gameStore.players.filter(p => !p.isOut && p.id !== gameStore.blameVictim!.id)
          const target = targets[Math.floor(Math.random() * targets.length)]
          handleBlame(target)
        }
      }
    ]
  }
}

function handleBlame(target: Player) {
  showBlameTargets.value = false
  gameStore.phase = 'respond'
  gameStore.blameTarget = target
  
  if (target.isHuman) {
    actionMessage.value = `${gameStore.blameVictim!.name} 把锅甩给了你！认怂还是硬刚？`
    actionButtons.value = [
      {
        text: '认怂（各记1警告）',
        type: 'default',
        action: () => handleResponse('fold')
      },
      {
        text: '硬刚（比大小）',
        type: 'primary',
        action: () => handleResponse('fight')
      }
    ]
  } else {
    actionMessage.value = `${gameStore.blameVictim!.name} 把锅甩给了 ${target.name}！`
    actionButtons.value = [
      {
        text: '继续',
        type: 'primary',
        action: () => {
          const response = target.warnings >= 1 || target.handCards.length === 0 ? 'fold' : 
                          (Math.random() > 0.4 ? 'fight' : 'fold')
          handleResponse(response)
        }
      }
    ]
  }
}

function handleResponse(response: 'fold' | 'fight') {
  gameStore.phase = 'resolve'
  
  if (response === 'fold') {
    gameStore.blameVictim!.warnings++
    gameStore.blameTarget!.warnings++
    gameStore.checkEliminations()
    
    const winner = gameStore.checkWinner()
    if (winner) {
      emitEndGame(winner)
      return
    }
    
    actionMessage.value = '两人各记1警告！'
    actionButtons.value = [
      {
        text: '继续',
        type: 'primary',
        action: () => nextRound()
      }
    ]
  } else {
    showFight()
  }
}

function showFight() {
  actionMessage.value = '硬刚！两人各出一张牌比大小！'
  actionButtons.value = [
    {
      text: '开牌',
      type: 'primary',
      action: () => resolveFight()
    }
  ]
}

function resolveFight() {
  const victim = gameStore.blameVictim!
  const target = gameStore.blameTarget!
  
  const victimCard = victim.handCards.length > 0 ? 
    victim.handCards.splice(Math.floor(Math.random() * victim.handCards.length), 1)[0] :
    { rank: { value: 0, name: '❓' }, suit: { symbol: '❓', color: 'red' } as any
  
  const targetCard = target.handCards.length > 0 ?
    (target.isHuman ? 
      target.handCards.splice(0, 1)[0] :
      target.handCards.splice(Math.floor(Math.random() * target.handCards.length), 1)[0]) :
    { rank: { value: 0, name: '❓' }, suit: { symbol: '❓', color: 'red' } as any
  
  const victimValue = victimCard.rank.value
  const targetValue = targetCard.rank.value
  
  let eliminated: Player
  if (targetValue > victimValue) {
    eliminated = victim
  } else if (victimValue > targetValue) {
    eliminated = target
  } else {
    eliminated = Math.random() > 0.5 ? victim : target
  }
  
  eliminated.isOut = true
  eliminated.handCards = []
  
  const winner = gameStore.checkWinner()
  if (winner) {
    emitEndGame(winner)
    return
  }
  
  actionMessage.value = `${eliminated.name} 被淘汰了！`
  actionButtons.value = [
    {
      text: '继续',
      type: 'primary',
      action: () => nextRound()
    }
  ]
}

function nextRound() {
  gameStore.nextRound()
  startTargetPhase()
}

function startTargetPhase() {
  gameStore.setTargetCard()
  actionMessage.value = `翻牌：${gameStore.targetCard!.rank.name}${gameStore.targetCard!.suitSymbol} → ${gameStore.targetColor === 'red' ? '红牌×2' : '黑牌×2'}`
  actionButtons.value = [
    {
      text: '继续',
      type: 'primary',
      action: () => startPlayPhase()
    }
  ]
}

function startPlayPhase() {
  gameStore.phase = 'play'
  gameStore.playedCards = []
  gameStore.selectCard(-1 as any)
  
  if (gameStore.players[0].isOut) {
    actionMessage.value = '你已被淘汰，观战中...'
    actionButtons.value = []
    setTimeout(() => {
      gameStore.aiPlayCards()
      gameStore.phase = 'show'
      actionMessage.value = '所有人都出完牌了...'
      actionButtons.value = [
        {
          text: '查看结果',
          type: 'primary',
          action: () => resolvePlayPhase()
        }
      ]
    }, 1000)
  } else {
    actionMessage.value = '请选择一张牌出牌'
    actionButtons.value = []
  }
}

const emit = defineEmits<{
  endGame: [winner: Player]
}>()

function emitEndGame(winner: Player) {
  emit('endGame', winner)
}

// 初始化
function init() {
  startTargetPhase()
}

defineExpose({
  init
})
</script>

<style scoped>
.game-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
}

.round-info {
  font-size: 1.2rem;
}

.target-card {
  display: flex;
  align-items: center;
  gap: 15px;
}

.target-label {
  font-size: 1.1rem;
}

.players-area {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.played-cards-area {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
}

.played-cards-title {
  font-size: 1.2rem;
  margin-bottom: 15px;
  text-align: center;
}

.played-cards {
  display: flex;
  gap: 20px;
  justify-content: center;
  flex-wrap: wrap;
}

.played-card-item {
  text-align: center;
}

.played-card-item .player-name {
  font-size: 0.9rem;
  margin-bottom: 8px;
}

.played-card-item .score {
  font-size: 0.8rem;
  color: #0f4c75;
  margin-top: 5px;
}

.action-area {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 25px;
  text-align: center;
}

.action-message {
  font-size: 1.3rem;
  margin-bottom: 20px;
  color: #0f4c75;
}

.action-buttons {
  display: flex;
  gap: 15px;
  justify-content: center;
  flex-wrap: wrap;
}

.blame-targets {
  display: flex;
  gap: 15px;
  justify-content: center;
  flex-wrap: wrap;
  margin-top: 15px;
}

.blame-target {
  padding: 12px 24px;
  background: rgba(233, 69, 96, 0.2);
  border: 2px solid #e94560;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.blame-target:hover {
  background: rgba(233, 69, 96, 0.4);
  transform: scale(1.05);
}
</style>
