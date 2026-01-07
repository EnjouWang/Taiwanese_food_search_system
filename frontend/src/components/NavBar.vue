<template>
  <nav class="navbar">
    <div class="navbar-container">
      <!-- Logo / 標題 -->
      <router-link to="/" class="navbar-logo">
        <h1 class="logo-text">台灣小吃搜尋引擎</h1>
      </router-link>
      
      <!-- 導航按鈕 -->
      <div class="navbar-menu">
        <router-link 
          to="/random" 
          class="nav-button"
          :class="{ active: $route.path === '/random' }"
        >
          🎲 今天吃什麼
        </router-link>
      </div>
    </div>
  </nav>
</template>

<script>
export default {
  name: 'NavBar'
}
</script>

<style scoped>
.navbar {
  background: linear-gradient(135deg, #d4a373 0%, #c89666 100%);
  border-bottom: 5px solid var(--color-border);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
  position: sticky;
  top: 0;
  z-index: 100;
  animation: slideDown 0.5s ease-out;
}

@keyframes slideDown {
  from {
    transform: translateY(-100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.navbar-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: var(--spacing-md) var(--spacing-lg);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.navbar-logo {
  text-decoration: none;
  cursor: pointer;
  transition: transform var(--transition-fast);
}

.navbar-logo:hover {
  transform: scale(1.05);
}

.logo-text {
  font-size: 1.8em;
  color: var(--color-primary-dark);
  text-shadow: 2px 2px 0 var(--color-accent);
  margin: 0;
  letter-spacing: 3px;
}

.navbar-menu {
  display: flex;
  gap: var(--spacing-md);
  align-items: center;
}

.nav-button {
  background: var(--color-primary);
  color: var(--color-accent);
  padding: 12px 24px;
  border-radius: 25px;
  font-weight: 700;
  font-size: 1.1em;
  text-decoration: none;
  border: 3px solid var(--color-primary-dark);
  box-shadow: var(--shadow-button);
  transition: all var(--transition-fast);
  display: inline-block;
}

.nav-button:hover {
  transform: translateY(-3px);
  box-shadow: 5px 5px 0 rgba(0, 0, 0, 0.4);
}

.nav-button:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 rgba(0, 0, 0, 0.3);
}

.nav-button.active {
  background: var(--color-primary-dark);
  color: white;
}

/* 響應式設計 */
@media (max-width: 768px) {
  .navbar-container {
    padding: var(--spacing-sm) var(--spacing-md);
  }
  
  .logo-text {
    font-size: 1.3em;
    letter-spacing: 2px;
  }
  
  .nav-button {
    padding: 10px 18px;
    font-size: 1em;
  }
}

@media (max-width: 480px) {
  .navbar-container {
    flex-direction: column;
    gap: var(--spacing-sm);
  }
  
  .navbar-menu {
    width: 100%;
    justify-content: center;
  }
}
</style>