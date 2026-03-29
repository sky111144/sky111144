<template>
  <div 
    :class="['card', card.color, { selected, small }]"
    @click="handleClick"
  >
    <div v-if="!faceDown" class="rank">{{ card.rank }}</div>
    <div v-if="!faceDown" class="suit">{{ card.suitSymbol }}</div>
  </div>
</template>

<script setup lang="ts">
import type { Card } from '../stores/game'

interface Props {
  card: Card
  selected?: boolean
  small?: boolean
  faceDown?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  selected: false,
  small: false,
  faceDown: false
})

const emit = defineEmits<{
  click: []
}>()

function handleClick() {
  if (!props.faceDown) {
    emit('click')
  }
}
</script>

<style scoped>
.card {
  width: 80px;
  height: 112px;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  font-weight: bold;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.card.small {
  width: 50px;
  height: 70px;
}

.card.red {
  background: linear-gradient(135deg, #fff 0%, #f5f5f5 100%);
  color: #e94560;
  border: 2px solid #e94560;
}

.card.black {
  background: linear-gradient(135deg, #fff 0%, #f5f5f5 100%);
  color: #1a1a2e;
  border: 2px solid #1a1a2e;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.4);
}

.card.selected {
  transform: translateY(-10px);
  box-shadow: 0 10px 25px rgba(233, 69, 96, 0.6);
  border: 3px solid #e94560;
}

.card .rank {
  font-size: 1.8rem;
}

.card.small .rank {
  font-size: 1.2rem;
}

.card .suit {
  font-size: 1.5rem;
}

.card.small .suit {
  font-size: 1rem;
}
</style>
