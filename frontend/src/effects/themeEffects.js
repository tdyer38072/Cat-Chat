// Theme Effects Engine for CAT CHAT
// Handles canvas and DOM animations triggered by theme selections

let activeEffects = [];
let animationFrameId = null;

// Main function to trigger theme effects
export function triggerThemeEffects(effects) {
  // Clear existing effects
  clearAllEffects();
  
  if (!effects || typeof effects !== 'object') return;

  // Start each enabled effect
  Object.entries(effects).forEach(([effectName, enabled]) => {
    if (enabled && effectFunctions[effectName]) {
      try {
        effectFunctions[effectName]();
      } catch (error) {
        console.warn(`Failed to start effect ${effectName}:`, error);
      }
    }
  });
}

// Clear all running effects
export function clearAllEffects() {
  // Stop animation frame
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId);
    animationFrameId = null;
  }

  // Clean up active effects
  activeEffects.forEach(effect => {
    if (effect.cleanup) effect.cleanup();
  });
  activeEffects = [];

  // Remove effect canvas elements
  document.querySelectorAll('.theme-effect-canvas').forEach(canvas => {
    canvas.remove();
  });
}

// Create canvas for effects
function createEffectCanvas(id, zIndex = 1000) {
  const existing = document.getElementById(id);
  if (existing) existing.remove();

  const canvas = document.createElement('canvas');
  canvas.id = id;
  canvas.className = 'theme-effect-canvas';
  canvas.style.cssText = `
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: ${zIndex};
  `;
  
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  
  document.body.appendChild(canvas);
  
  // Handle resize
  const resizeHandler = () => {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  };
  window.addEventListener('resize', resizeHandler);
  
  return {
    canvas,
    ctx: canvas.getContext('2d'),
    cleanup: () => {
      window.removeEventListener('resize', resizeHandler);
      canvas.remove();
    }
  };
}

// Snow fall effect ❄️
function snowFall() {
  const { canvas, ctx, cleanup } = createEffectCanvas('snow-effect');
  const snowflakes = [];
  
  // Create snowflakes
  for (let i = 0; i < 100; i++) {
    snowflakes.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      size: Math.random() * 3 + 1,
      speed: Math.random() * 1 + 0.5,
      opacity: Math.random() * 0.6 + 0.4
    });
  }
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    snowflakes.forEach(flake => {
      ctx.save();
      ctx.globalAlpha = flake.opacity;
      ctx.fillStyle = 'white';
      ctx.beginPath();
      ctx.arc(flake.x, flake.y, flake.size, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      
      flake.y += flake.speed;
      flake.x += Math.sin(flake.y * 0.01) * 0.5;
      
      if (flake.y > canvas.height) {
        flake.y = -flake.size;
        flake.x = Math.random() * canvas.width;
      }
    });
    
    animationFrameId = requestAnimationFrame(animate);
  }
  
  animate();
  activeEffects.push({ id: 'snow', cleanup });
}

// Santa flyby effect 🎅
function santaFlyby() {
  const { canvas, ctx, cleanup } = createEffectCanvas('santa-effect', 1001);
  let santaX = -100;
  let santaY = 50;
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw Santa (simple representation)
    ctx.fillStyle = 'red';
    ctx.fillRect(santaX, santaY, 60, 40);
    ctx.fillStyle = 'white';
    ctx.fillRect(santaX + 10, santaY + 10, 40, 20);
    ctx.fillStyle = 'pink';
    ctx.fillRect(santaX + 25, santaY + 15, 10, 10);
    
    // Draw sleigh trail
    ctx.strokeStyle = 'rgba(255, 215, 0, 0.6)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(santaX - 20, santaY + 20);
    ctx.lineTo(santaX - 50, santaY + 25);
    ctx.stroke();
    
    santaX += 3;
    santaY += Math.sin(santaX * 0.01) * 2;
    
    if (santaX < canvas.width + 100) {
      animationFrameId = requestAnimationFrame(animate);
    } else {
      cleanup();
    }
  }
  
  animate();
  activeEffects.push({ id: 'santa', cleanup });
}

// Cat walk effect 🐈
function catWalkLoop() {
  const { canvas, ctx, cleanup } = createEffectCanvas('cat-effect');
  let catX = -80;
  let catY = canvas.height - 100;
  let direction = 1;
  let animFrame = 0;
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Simple cat drawing
    const catWidth = 60;
    const catHeight = 40;
    
    // Cat body
    ctx.fillStyle = '#888';
    ctx.fillRect(catX, catY, catWidth, catHeight);
    
    // Cat head
    ctx.fillStyle = '#888';
    ctx.beginPath();
    ctx.arc(catX + (direction > 0 ? catWidth - 15 : 15), catY - 10, 20, 0, Math.PI * 2);
    ctx.fill();
    
    // Cat ears
    ctx.fillStyle = '#666';
    ctx.beginPath();
    ctx.moveTo(catX + (direction > 0 ? catWidth - 25 : 5), catY - 20);
    ctx.lineTo(catX + (direction > 0 ? catWidth - 15 : 15), catY - 30);
    ctx.lineTo(catX + (direction > 0 ? catWidth - 5 : 25), catY - 20);
    ctx.fill();
    
    // Cat tail (animated)
    ctx.strokeStyle = '#888';
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.moveTo(catX + (direction > 0 ? 5 : catWidth - 5), catY + 20);
    ctx.quadraticCurveTo(
      catX + (direction > 0 ? -20 : catWidth + 20), 
      catY + 10 + Math.sin(animFrame * 0.3) * 10,
      catX + (direction > 0 ? -30 : catWidth + 30), 
      catY - 10
    );
    ctx.stroke();
    
    catX += direction * 1;
    animFrame++;
    
    // Turn around at edges
    if (catX > canvas.width + 50) {
      direction = -1;
      catX = canvas.width + 50;
    } else if (catX < -80) {
      direction = 1;
      catX = -80;
    }
    
    animationFrameId = requestAnimationFrame(animate);
  }
  
  animate();
  activeEffects.push({ id: 'cat', cleanup });
}

// Floating hearts effect 💘
function floatingHearts() {
  const { canvas, ctx, cleanup } = createEffectCanvas('hearts-effect');
  const hearts = [];
  
  // Create hearts
  for (let i = 0; i < 15; i++) {
    hearts.push({
      x: Math.random() * canvas.width,
      y: canvas.height + Math.random() * 200,
      size: Math.random() * 20 + 10,
      speed: Math.random() * 1 + 0.5,
      opacity: Math.random() * 0.7 + 0.3,
      rotation: Math.random() * Math.PI * 2
    });
  }
  
  function drawHeart(x, y, size) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size / 20, size / 20);
    
    ctx.fillStyle = 'rgba(255, 105, 180, 0.8)';
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.bezierCurveTo(-10, -10, -25, -5, -15, 5);
    ctx.bezierCurveTo(-15, 15, 0, 25, 0, 25);
    ctx.bezierCurveTo(0, 25, 15, 15, 15, 5);
    ctx.bezierCurveTo(25, -5, 10, -10, 0, 0);
    ctx.fill();
    
    ctx.restore();
  }
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    hearts.forEach(heart => {
      ctx.save();
      ctx.globalAlpha = heart.opacity;
      drawHeart(heart.x, heart.y, heart.size);
      ctx.restore();
      
      heart.y -= heart.speed;
      heart.x += Math.sin(heart.y * 0.01) * 0.5;
      heart.rotation += 0.02;
      
      if (heart.y < -heart.size) {
        heart.y = canvas.height + heart.size;
        heart.x = Math.random() * canvas.width;
      }
    });
    
    animationFrameId = requestAnimationFrame(animate);
  }
  
  animate();
  activeEffects.push({ id: 'hearts', cleanup });
}

// Fire embers effect 🔥
function fireEmbers() {
  const { canvas, ctx, cleanup } = createEffectCanvas('fire-effect');
  const embers = [];
  
  // Create embers
  for (let i = 0; i < 50; i++) {
    embers.push({
      x: Math.random() * canvas.width,
      y: canvas.height + Math.random() * 100,
      size: Math.random() * 4 + 1,
      speed: Math.random() * 2 + 1,
      opacity: Math.random() * 0.8 + 0.2,
      life: Math.random() * 100 + 50
    });
  }
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    embers.forEach((ember, index) => {
      ctx.save();
      ctx.globalAlpha = ember.opacity * (ember.life / 100);
      
      // Create gradient for ember glow
      const gradient = ctx.createRadialGradient(
        ember.x, ember.y, 0,
        ember.x, ember.y, ember.size * 2
      );
      gradient.addColorStop(0, '#ff6b35');
      gradient.addColorStop(0.5, '#ff8e53');
      gradient.addColorStop(1, 'transparent');
      
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(ember.x, ember.y, ember.size * 2, 0, Math.PI * 2);
      ctx.fill();
      
      ctx.restore();
      
      ember.y -= ember.speed;
      ember.x += (Math.random() - 0.5) * 2;
      ember.life--;
      
      if (ember.life <= 0 || ember.y < -ember.size) {
        embers[index] = {
          x: Math.random() * canvas.width,
          y: canvas.height + ember.size,
          size: Math.random() * 4 + 1,
          speed: Math.random() * 2 + 1,
          opacity: Math.random() * 0.8 + 0.2,
          life: Math.random() * 100 + 50
        };
      }
    });
    
    animationFrameId = requestAnimationFrame(animate);
  }
  
  animate();
  activeEffects.push({ id: 'fire', cleanup });
}

// Ghost passes effect 👻
function ghostPasses() {
  const { canvas, ctx, cleanup } = createEffectCanvas('ghost-effect');
  let ghostX = -100;
  let ghostY = Math.random() * (canvas.height - 200) + 100;
  let opacity = 0;
  let fadeDirection = 1;
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Fade in/out effect
    opacity += fadeDirection * 0.02;
    if (opacity >= 0.7) fadeDirection = -1;
    if (opacity <= 0) fadeDirection = 1;
    
    ctx.save();
    ctx.globalAlpha = opacity;
    
    // Draw ghost
    ctx.fillStyle = 'white';
    ctx.beginPath();
    ctx.arc(ghostX + 30, ghostY + 20, 25, 0, Math.PI * 2);
    ctx.fill();
    
    // Ghost body
    ctx.fillRect(ghostX + 5, ghostY + 35, 50, 40);
    
    // Ghost tail (wavy bottom)
    ctx.beginPath();
    ctx.moveTo(ghostX + 5, ghostY + 75);
    for (let i = 0; i < 6; i++) {
      ctx.lineTo(ghostX + 5 + i * 8, ghostY + 75 + (i % 2 ? 10 : 0));
    }
    ctx.lineTo(ghostX + 55, ghostY + 75);
    ctx.lineTo(ghostX + 55, ghostY + 35);
    ctx.closePath();
    ctx.fill();
    
    // Ghost eyes
    ctx.fillStyle = 'black';
    ctx.beginPath();
    ctx.arc(ghostX + 22, ghostY + 15, 3, 0, Math.PI * 2);
    ctx.arc(ghostX + 38, ghostY + 15, 3, 0, Math.PI * 2);
    ctx.fill();
    
    ctx.restore();
    
    ghostX += 2;
    ghostY += Math.sin(ghostX * 0.02) * 1;
    
    if (ghostX < canvas.width + 100) {
      animationFrameId = requestAnimationFrame(animate);
    } else {
      // Reset for next pass
      setTimeout(() => {
        ghostX = -100;
        ghostY = Math.random() * (canvas.height - 200) + 100;
        animate();
      }, Math.random() * 5000 + 3000);
    }
  }
  
  animate();
  activeEffects.push({ id: 'ghost', cleanup });
}

// Sparkle trail effect ✨
function sparkleTrail() {
  const { canvas, ctx, cleanup } = createEffectCanvas('sparkle-effect');
  const sparkles = [];
  
  // Add sparkles on mouse move
  const addSparkle = (x, y) => {
    for (let i = 0; i < 3; i++) {
      sparkles.push({
        x: x + (Math.random() - 0.5) * 20,
        y: y + (Math.random() - 0.5) * 20,
        size: Math.random() * 3 + 1,
        life: 30,
        maxLife: 30,
        vx: (Math.random() - 0.5) * 2,
        vy: (Math.random() - 0.5) * 2
      });
    }
  };
  
  const mouseMoveHandler = (e) => {
    addSparkle(e.clientX, e.clientY);
  };
  
  document.addEventListener('mousemove', mouseMoveHandler);
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    sparkles.forEach((sparkle, index) => {
      if (sparkle.life <= 0) {
        sparkles.splice(index, 1);
        return;
      }
      
      ctx.save();
      ctx.globalAlpha = sparkle.life / sparkle.maxLife;
      ctx.fillStyle = '#ffd700';
      ctx.shadowBlur = 10;
      ctx.shadowColor = '#ffd700';
      
      ctx.beginPath();
      ctx.arc(sparkle.x, sparkle.y, sparkle.size, 0, Math.PI * 2);
      ctx.fill();
      
      // Draw sparkle rays
      ctx.strokeStyle = '#ffd700';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(sparkle.x - sparkle.size * 2, sparkle.y);
      ctx.lineTo(sparkle.x + sparkle.size * 2, sparkle.y);
      ctx.moveTo(sparkle.x, sparkle.y - sparkle.size * 2);
      ctx.lineTo(sparkle.x, sparkle.y + sparkle.size * 2);
      ctx.stroke();
      
      ctx.restore();
      
      sparkle.x += sparkle.vx;
      sparkle.y += sparkle.vy;
      sparkle.life--;
    });
    
    animationFrameId = requestAnimationFrame(animate);
  }
  
  animate();
  
  const cleanupFunc = () => {
    document.removeEventListener('mousemove', mouseMoveHandler);
    cleanup();
  };
  
  activeEffects.push({ id: 'sparkle', cleanup: cleanupFunc });
}

// Map of available effect functions
const effectFunctions = {
  snow_fall: snowFall,
  santa_flyby: santaFlyby,
  slinky_cat_walk: catWalkLoop,
  cat_walk_loop: catWalkLoop,
  hearts_float: floatingHearts,
  floating_hearts: floatingHearts,
  ember_overlay: fireEmbers,
  fire_rise: fireEmbers,
  ghost_passes: ghostPasses,
  sparkle_trails: sparkleTrail,
  sparkle_trail: sparkleTrail
};

// Cleanup when page unloads
window.addEventListener('beforeunload', clearAllEffects);