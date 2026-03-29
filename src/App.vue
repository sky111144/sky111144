<template>
  <div class="app-container">
    <div class="header">
      <h1>🃏 绩效大逃杀</h1>
    </div>

    <!-- 开始界面 -->
    <div v-if="currentScreen === 'start'" class="game-screen start-screen">
      <h2>准备好了吗？</h2>
      <div class="player-count">
        <label>玩家数量（包含你）：</label>
        <el-select v-model="playerCount" style="width: 200px;">
          <el-option label="3人" :value="3" />
          <el-option label="4人" :value="4" />
          <el-option label="5人" :value="5" />
          <el-option label="6人" :value="6" />
        </el-select>
      </div>
      <el-button type="primary" size="large" @click="startGame">开始游戏</el-button>
    </div>

    <!-- 游戏界面 -->
    <div v-else-if="currentScreen === 'game'" class="game-screen">
      <GameScreen ref="gameScreenRef" @end-game="handleEndGame" />
    </div>

    <!-- 结束界面 -->
    <div v-else-if="currentScreen === 'end'" class="game-screen end-screen">
      <div class="trophy">🏆</div>
      <div class="winner-announce">{{ winnerName }} 获胜！</div>
      <el-button type="primary" size="large" @click="restartGame">再来一局</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElButton, ElSelect, ElOption } from 'element-plus'
import GameScreen from './components/GameScreen.vue'
import { useGameStore, type Player } from './stores/game'

const gameStore = useGameStore()

const currentScreen = ref<'start' | 'game' | 'end'>('start')
const playerCount = ref(4)
const winnerName = ref('')
const gameScreenRef = ref<InstanceType<typeof GameScreen>>()

function startGame() {
  gameStore.initGame(playerCount.value)
  currentScreen.value = 'game'
  setTimeout(() => {
    gameScreenRef.value?.init()
  }, 0)
}

function handleEndGame(winner: Player) {
  winnerName.value = winner.name
  currentScreen.value = 'end'
}

function restartGame() {
  currentScreen.value = 'start'
}
</script>

<style>
.app-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  min-height: 100vh;
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 2.5rem;
  color: #e94560;
  text-shadow: 0 0 20px rgba(233, 69, 96, 0.5);
}

.game-screen {
  display: block;
}

.start-screen {
  text-align: center;
  padding: 50px 20px;
}

.start-screen h2 {
  font-size: 2rem;
  margin-bottom: 30px;
  color: #0f4c75;
}

.player-count {
  margin-bottom: 30px;
}

.player-count label {
  display: block;
  margin-bottom: 10px;
  font-size: 1.2rem;
}

.end-screen {
  text-align: center;
  padding: 50px 20px;
}

.trophy {
  font-size: 5rem;
  margin-bottom: 30px;
}

.winner-announce {
  font-size: 3rem;
  color: #e94560;
  margin-bottom: 30px;
  text-shadow: 0 0 30px rgba(233, 69, 96, 0.6);
}
</style>
