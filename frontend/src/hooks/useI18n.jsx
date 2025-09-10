// [CLAUDE ENHANCEMENT] - Complete i18n system for CAT CHAT
import React, { createContext, useContext, useState, useEffect } from 'react';

// Available languages
export const LANGUAGES = {
  en: { code: 'en', name: 'English', flag: '🇺🇸' },
  es: { code: 'es', name: 'Español', flag: '🇪🇸' },
  fr: { code: 'fr', name: 'Français', flag: '🇫🇷' },
  de: { code: 'de', name: 'Deutsch', flag: '🇩🇪' },
  it: { code: 'it', name: 'Italiano', flag: '🇮🇹' },
  pt: { code: 'pt', name: 'Português', flag: '🇵🇹' },
  ru: { code: 'ru', name: 'Русский', flag: '🇷🇺' },
  ja: { code: 'ja', name: '日本語', flag: '🇯🇵' },
  ko: { code: 'ko', name: '한국어', flag: '🇰🇷' },
  zh: { code: 'zh', name: '中文', flag: '🇨🇳' }
};

// I18n Context
const I18nContext = createContext({
  language: 'en',
  setLanguage: () => {},
  t: (key) => key,
  languages: LANGUAGES
});

// Translation cache
let translationCache = {};

// Load translation file
const loadTranslations = async (language) => {
  if (translationCache[language]) {
    return translationCache[language];
  }

  try {
    // Try to load from public/i18n directory first
    const response = await fetch(`/i18n/${language}.json`);
    if (response.ok) {
      const translations = await response.json();
      translationCache[language] = translations;
      return translations;
    }
  } catch (error) {
    console.warn(`Failed to load translations for ${language}:`, error);
  }

  // Fallback to English if loading fails
  if (language !== 'en') {
    return loadTranslations('en');
  }

  // Return empty object if even English fails
  return {};
};

// I18n Provider Component
export function I18nProvider({ children }) {
  const [language, setLanguageState] = useState('en');
  const [translations, setTranslations] = useState({});
  const [isLoading, setIsLoading] = useState(true);

  // Load saved language preference
  useEffect(() => {
    const savedLanguage = localStorage.getItem('catchat_language') || 'en';
    setLanguageState(savedLanguage);
    loadLanguageTranslations(savedLanguage);
  }, []);

  // Load translations for current language
  const loadLanguageTranslations = async (lang) => {
    setIsLoading(true);
    try {
      const translationData = await loadTranslations(lang);
      setTranslations(translationData);
    } catch (error) {
      console.error('Error loading translations:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Change language
  const setLanguage = async (newLanguage) => {
    if (newLanguage === language) return;
    
    setLanguageState(newLanguage);
    localStorage.setItem('catchat_language', newLanguage);
    await loadLanguageTranslations(newLanguage);
  };

  // Translation function
  const t = (key, params = {}) => {
    if (!key) return '';
    
    let translation = translations[key];
    
    // If translation not found, try English fallback
    if (!translation && language !== 'en') {
      translation = translationCache.en?.[key];
    }
    
    // If still not found, return the key
    if (!translation) {
      console.warn(`Translation missing for key: ${key}`);
      return key;
    }

    // Replace parameters in translation
    if (Object.keys(params).length > 0) {
      return translation.replace(/\{\{(\w+)\}\}/g, (match, param) => {
        return params[param] || match;
      });
    }

    return translation;
  };

  const value = {
    language,
    setLanguage,
    t,
    languages: LANGUAGES,
    isLoading
  };

  return (
    <I18nContext.Provider value={value}>
      {children}
    </I18nContext.Provider>
  );
}

// Hook to use i18n
export function useI18n() {
  const context = useContext(I18nContext);
  if (!context) {
    throw new Error('useI18n must be used within an I18nProvider');
  }
  return context;
}

// Language Selector Component
export function LanguageSelector({ style = {} }) {
  const { language, setLanguage, languages } = useI18n();
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div style={{ position: 'relative', ...style }}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          padding: '0.5rem 0.75rem',
          background: 'white',
          border: '1px solid #d1d5db',
          borderRadius: '0.375rem',
          cursor: 'pointer',
          fontSize: '0.875rem',
          transition: 'all 0.2s'
        }}
      >
        <span>{languages[language]?.flag}</span>
        <span>{languages[language]?.name}</span>
        <span style={{ marginLeft: 'auto' }}>{isOpen ? '▲' : '▼'}</span>
      </button>

      {isOpen && (
        <div style={{
          position: 'absolute',
          top: '100%',
          left: 0,
          right: 0,
          background: 'white',
          border: '1px solid #d1d5db',
          borderRadius: '0.375rem',
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
          zIndex: 50,
          maxHeight: '200px',
          overflowY: 'auto'
        }}>
          {Object.entries(languages).map(([code, lang]) => (
            <button
              key={code}
              onClick={() => {
                setLanguage(code);
                setIsOpen(false);
              }}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                width: '100%',
                padding: '0.5rem 0.75rem',
                background: language === code ? '#f3f4f6' : 'transparent',
                border: 'none',
                cursor: 'pointer',
                fontSize: '0.875rem',
                textAlign: 'left',
                transition: 'background-color 0.2s'
              }}
              onMouseEnter={(e) => e.target.style.background = '#f9fafb'}
              onMouseLeave={(e) => e.target.style.background = language === code ? '#f3f4f6' : 'transparent'}
            >
              <span>{lang.flag}</span>
              <span>{lang.name}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
