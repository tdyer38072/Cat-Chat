import { useState, useEffect } from 'react';

export default function useThemeManager() {
  const [currentTheme, setCurrentTheme] = useState(null);
  const [themes, setThemes] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  // Load themes from backend or fallback
  const loadThemes = async () => {
    try {
      setIsLoading(true);
      
      // Try to fetch from backend API first
      const response = await fetch('/api/themes');
      if (response.ok) {
        const data = await response.json();
        setThemes(data.themes || []);
        return data.themes || [];
      }
      
      // Fallback: load from settings or localStorage
      const stored = localStorage.getItem('CAT_CHAT_THEMES');
      if (stored) {
        const parsed = JSON.parse(stored);
        setThemes(parsed);
        return parsed;
      }

      // Default themes if nothing found
      return [];
      
    } catch (error) {
      console.error('Failed to load themes:', error);
      return [];
    } finally {
      setIsLoading(false);
    }
  };

  // Load current theme from settings
  const loadCurrentTheme = async () => {
    try {
      // Priority: localStorage > cat_chat_settings.json > default
      let themeId = localStorage.getItem('ACTIVE_THEME');
      
      if (!themeId) {
        // Try to load from settings file
        const response = await fetch('/api/settings/load');
        if (response.ok) {
          const settings = await response.json();
          themeId = settings.active_theme || 'cozy_vibes';
        } else {
          themeId = 'cozy_vibes'; // fallback default
        }
      }

      setCurrentTheme(themeId);
      return themeId;
      
    } catch (error) {
      console.error('Failed to load current theme:', error);
      setCurrentTheme('cozy_vibes');
      return 'cozy_vibes';
    }
  };

  // Apply theme to DOM
  const applyTheme = (theme) => {
    if (!theme) return;

    const body = document.body;
    
    // Remove existing theme classes
    const existingThemeClasses = Array.from(body.classList).filter(cls => 
      cls.startsWith('theme-') || cls.startsWith('dark-') || cls.startsWith('light-')
    );
    existingThemeClasses.forEach(cls => body.classList.remove(cls));

    // Add new theme class
    if (theme.css_class) {
      body.classList.add(theme.css_class);
    }

    // Trigger theme effects if available
    if (theme.effects && typeof window !== 'undefined') {
      // Dynamically import and trigger effects
      import('../effects/themeEffects.js')
        .then(effectsModule => {
          if (effectsModule.triggerThemeEffects) {
            effectsModule.triggerThemeEffects(theme.effects);
          }
        })
        .catch(error => {
          console.warn('Theme effects not available:', error);
        });
    }

    // Store theme selection
    localStorage.setItem('ACTIVE_THEME', theme.id);
    
    // Emit theme change event for other components
    window.dispatchEvent(new CustomEvent('themeChanged', { 
      detail: { theme } 
    }));
  };

  // Switch to a new theme
  const switchTheme = async (themeId) => {
    const theme = themes.find(t => t.id === themeId);
    if (!theme) {
      console.error('Theme not found:', themeId);
      return false;
    }

    setCurrentTheme(themeId);
    applyTheme(theme);

    // Save to backend
    try {
      await fetch('/api/settings/theme', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          active_theme: themeId,
          theme_data: theme 
        })
      });
    } catch (error) {
      console.warn('Failed to save theme to backend:', error);
    }

    return true;
  };

  // Get theme by ID
  const getTheme = (themeId) => {
    return themes.find(t => t.id === themeId);
  };

  // Get current theme object
  const getCurrentTheme = () => {
    return getTheme(currentTheme);
  };

  // Initialize theme manager
  useEffect(() => {
    const initializeThemes = async () => {
      const loadedThemes = await loadThemes();
      const currentThemeId = await loadCurrentTheme();
      
      // Apply the current theme if themes are loaded
      if (loadedThemes.length > 0 && currentThemeId) {
        const theme = loadedThemes.find(t => t.id === currentThemeId);
        if (theme) {
          applyTheme(theme);
        }
      }
    };

    initializeThemes();
  }, []);

  // Update themes when they change
  useEffect(() => {
    if (themes.length > 0 && currentTheme) {
      const theme = getTheme(currentTheme);
      if (theme) {
        applyTheme(theme);
      }
    }
  }, [themes, currentTheme]);

  // Listen for theme change events from other components
  useEffect(() => {
    const handleThemeChange = (event) => {
      if (event.detail && event.detail.themeId) {
        switchTheme(event.detail.themeId);
      }
    };

    window.addEventListener('requestThemeChange', handleThemeChange);
    return () => window.removeEventListener('requestThemeChange', handleThemeChange);
  }, [themes]);

  return {
    currentTheme,
    themes,
    isLoading,
    switchTheme,
    getTheme,
    getCurrentTheme,
    applyTheme,
    loadThemes
  };
}