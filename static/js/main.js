// Main JavaScript functionality for Cinema World

document.addEventListener("DOMContentLoaded", () => {
    // Initialize all functionality
    initializeSearch()
    initializeMovieFilters()
    initializeFlashMessages()
    initializeScrollEffects()
    initializeLazyLoading()
  })
  
  // Search functionality
  function initializeSearch() {
    const searchForm = document.querySelector(".search-form")
    const searchInput = document.querySelector(".search-input")
  
    if (searchForm && searchInput) {
      // Add search suggestions (you can expand this)
      searchInput.addEventListener("input", function () {
        const query = this.value.trim()
        if (query.length > 2) {
          // You can add AJAX search suggestions here
          console.log("Searching for:", query)
        }
      })
  
      // Prevent empty searches
      searchForm.addEventListener("submit", (e) => {
        if (searchInput.value.trim() === "") {
          e.preventDefault()
          searchInput.focus()
        }
      })
    }
  }
  
  // Movie filtering functionality
  function initializeMovieFilters() {
    const filterButtons = document.querySelectorAll(".filter-btn")
    const movieCards = document.querySelectorAll(".movie-card")
  
    filterButtons.forEach((button) => {
      button.addEventListener("click", function () {
        const filter = this.dataset.filter || this.textContent.toLowerCase()
  
        // Update active button
        filterButtons.forEach((btn) => btn.classList.remove("active"))
        this.classList.add("active")
  
        // Filter movies
        movieCards.forEach((card) => {
          const cardType = card.dataset.type
  
          if (filter === "all" || cardType === filter) {
            card.style.display = "block"
            card.style.animation = "fadeIn 0.3s ease"
          } else {
            card.style.display = "none"
          }
        })
      })
    })
  }
  
  // Flash messages auto-hide
  function initializeFlashMessages() {
    const flashMessages = document.querySelectorAll(".flash-message")
  
    flashMessages.forEach((message) => {
      // Auto-hide after 5 seconds
      setTimeout(() => {
        message.style.animation = "slideOut 0.3s ease"
        setTimeout(() => {
          message.remove()
        }, 300)
      }, 5000)
  
      // Close button functionality
      const closeBtn = message.querySelector("button")
      if (closeBtn) {
        closeBtn.addEventListener("click", () => {
          message.style.animation = "slideOut 0.3s ease"
          setTimeout(() => {
            message.remove()
          }, 300)
        })
      }
    })
  }
  
  // Scroll effects
  function initializeScrollEffects() {
    const navbar = document.querySelector(".navbar")
    let lastScrollTop = 0
  
    window.addEventListener("scroll", () => {
      const scrollTop = window.pageYOffset || document.documentElement.scrollTop
  
      // Hide/show navbar on scroll
      if (scrollTop > lastScrollTop && scrollTop > 100) {
        navbar.style.transform = "translateY(-100%)"
      } else {
        navbar.style.transform = "translateY(0)"
      }
  
      lastScrollTop = scrollTop
  
      // Add background to navbar when scrolled
      if (scrollTop > 50) {
        navbar.style.background = "rgba(0, 0, 0, 0.98)"
      } else {
        navbar.style.background = "rgba(0, 0, 0, 0.95)"
      }
    })
  
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
      anchor.addEventListener("click", function (e) {
        e.preventDefault()
        const target = document.querySelector(this.getAttribute("href"))
        if (target) {
          target.scrollIntoView({
            behavior: "smooth",
            block: "start",
          })
        }
      })
    })
  }
  
  // Lazy loading for images
  function initializeLazyLoading() {
    const images = document.querySelectorAll("img[data-src]")
  
    const imageObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const img = entry.target
          img.src = img.dataset.src
          img.classList.remove("lazy")
          imageObserver.unobserve(img)
        }
      })
    })
  
    images.forEach((img) => imageObserver.observe(img))
  }
  
  // Utility functions
  function showLoading() {
    const loader = document.createElement("div")
    loader.className = "loading-spinner"
    loader.innerHTML = '<i class="fas fa-spinner fa-spin"></i>'
    document.body.appendChild(loader)
  }
  
  function hideLoading() {
    const loader = document.querySelector(".loading-spinner")
    if (loader) {
      loader.remove()
    }
  }
  
  // Add to watchlist functionality
  function addToWatchlist(movieId) {
    fetch(`/watchlist/add/${movieId}/`, {
      method: "POST",
      headers: {
        "X-CSRFToken": getCookie("csrftoken"),
        "Content-Type": "application/json",
      },
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.success) {
          showNotification("Added to watchlist!", "success")
          updateWatchlistButton(movieId, true)
        } else {
          showNotification("Failed to add to watchlist", "error")
        }
      })
      .catch((error) => {
        console.error("Error:", error)
        showNotification("An error occurred", "error")
      })
  }
  
  // Remove from watchlist functionality
  function removeFromWatchlist(movieId) {
    fetch(`/watchlist/remove/${movieId}/`, {
      method: "POST",
      headers: {
        "X-CSRFToken": getCookie("csrftoken"),
        "Content-Type": "application/json",
      },
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.success) {
          showNotification("Removed from watchlist!", "success")
          updateWatchlistButton(movieId, false)
        } else {
          showNotification("Failed to remove from watchlist", "error")
        }
      })
      .catch((error) => {
        console.error("Error:", error)
        showNotification("An error occurred", "error")
      })
  }
  
  // Update watchlist button state
  function updateWatchlistButton(movieId, inWatchlist) {
    const button = document.querySelector(`[data-movie-id="${movieId}"]`)
    if (button) {
      if (inWatchlist) {
        button.innerHTML = '<i class="fas fa-check"></i> In Watchlist'
        button.classList.add("in-watchlist")
      } else {
        button.innerHTML = '<i class="fas fa-plus"></i> Add to Watchlist'
        button.classList.remove("in-watchlist")
      }
    }
  }
  
  // Show notification
  function showNotification(message, type = "info") {
    const notification = document.createElement("div")
    notification.className = `flash-message flash-${type}`
    notification.innerHTML = `
          ${message}
          <button onclick="this.parentElement.remove()">&times;</button>
      `
  
    const container = document.querySelector(".flash-messages") || createNotificationContainer()
    container.appendChild(notification)
  
    // Auto-hide after 3 seconds
    setTimeout(() => {
      notification.style.animation = "slideOut 0.3s ease"
      setTimeout(() => {
        notification.remove()
      }, 300)
    }, 3000)
  }
  
  // Create notification container if it doesn't exist
  function createNotificationContainer() {
    const container = document.createElement("div")
    container.className = "flash-messages"
    document.body.appendChild(container)
    return container
  }
  
  // Get CSRF token
  function getCookie(name) {
    let cookieValue = null
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";")
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim()
        if (cookie.substring(0, name.length + 1) === name + "=") {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
          break
        }
      }
    }
    return cookieValue
  }
  
  // Add CSS animations
  const style = document.createElement("style")
  style.textContent = `
      @keyframes fadeIn {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
      }
      
      @keyframes slideOut {
          from { transform: translateX(0); opacity: 1; }
          to { transform: translateX(100%); opacity: 0; }
      }
      
      .loading-spinner {
          position: fixed;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          z-index: 9999;
          color: #e50914;
          font-size: 2rem;
      }
      
      .lazy {
          opacity: 0;
          transition: opacity 0.3s;
      }
      
      .navbar {
          transition: transform 0.3s ease, background 0.3s ease;
      }
  `
  document.head.appendChild(style)
  