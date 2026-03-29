<template>
  <div :class="['player-panel', { current: player.isHuman, out: player.isOut }]">
    <div class="player-header">
      <div class="player-name">{{ player.name }}{{ player.isHuman ? ' (你)' : '' }}</div>
      <div class="player-status">
        <div class="warnings">
          <div 
            v-for="i in 2" 
            :key="i"
            :class="['warning-dot', { active: i <= player.warnings }]"
          ></div>
        </div>
      </div>
    </div>
    <div class="player-cards">
      <template v-if="player.isOut">
        <div style="color: #e94560; font-weight: bold;">已淘汰</div>
      </template>
      <template v-else>
        <PlayingCard
          v-for="(card, index) in player.handCards"
          :key="card.id"
          :card="card"
          :small="true"
          :face-down="!player.isHuman"
          :selected="player.isHuman && selectedCardIndex === index"
          @click="handleCardClick(index)"
        />
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import PlayingCard from './PlayingCard.vue'
import type { Player, Card } from '../stores/game'

interface Props {
  player: Player
  selectedCardIndex: number | null
  canSelect: boolean
}

const props = defineProps<Props>()

const emit = defineEmits<{
  selectCard: [index: number]
}>()

function handleCardClick(index: number) {
  if (props.canSelect && props.player.isHuman && !props.player.isOut) {
    emit('selectCard', index)
  }
}
</script>

<style scoped>
.player-panel {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 20px;
  border: 2px solid transparent;
  transition: all 0.3s ease;
}

.player-panel.current {
  border-color: #e94560;
  box-shadow: 0 0 20px rgba(233, 69, 96, 0.3);
}

.player-panel.out {
  opacity: 0.5;
  filter: grayscale(50%);
}

.player-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.player-name {
  font-size: 1.2rem;
  font-weight: bold;
}

.player-status {
  display: flex;
  gap: 10px;
  align-items: center;
}

.warnings {
  display: flex;
  gap: 5px;
}

.warning-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #333;
  border: 1px solid #666;
}

.warning-dot.active {
  background: #e94560;
  border-color: #e94560;
  box-shadow: 0 0 8px rgba(233, 69, 96, 0.6);
}

.player-cards {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  min-height: 80px;
}
</style>
