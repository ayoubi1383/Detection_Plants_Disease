<script setup>
import usePdd, { SCREENS } from '../composables/usePdd.js'
import UploadScreen from '../components/screens/UploadScreen.vue'
import PreviewScreen from '../components/screens/PreviewScreen.vue'
import AnalyzingScreen from '../components/screens/AnalyzingScreen.vue'
import ResultsScreen from '../components/screens/ResultsScreen.vue'
import ErrorScreen from '../components/screens/ErrorScreen.vue'

const { state } = usePdd()
</script>

<template>
  <main>
    <UploadScreen v-if="state.screen === SCREENS.upload" />
    <PreviewScreen v-else-if="state.screen === SCREENS.preview" />
    <AnalyzingScreen v-else-if="state.screen === SCREENS.analyzing" />
    <ResultsScreen v-else-if="state.screen === SCREENS.results" />
    <ErrorScreen v-else-if="state.screen === SCREENS.error" />
  </main>
</template>
