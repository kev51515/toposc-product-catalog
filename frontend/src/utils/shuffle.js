/**
 * Fisher-Yates shuffle — returns a new shuffled array (does not mutate input).
 * Shared across QuizSystem, Flashcards, and SpecChallenge to avoid duplication.
 */
export function shuffleArray(arr) {
  const a = [...arr]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]]
  }
  return a
}
