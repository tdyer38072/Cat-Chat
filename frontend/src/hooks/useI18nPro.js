// [CLAUDE ENHANCEMENT] - Professional translation management system
import React, { createContext, useContext, useState, useEffect } from 'react';

// Professional language definitions with regional variants
export const LANGUAGES = {
  // English variants
  'en': { code: 'en', name: 'English (US)', flag: '🇺🇸', region: 'US', rtl: false },
  'en-GB': { code: 'en-GB', name: 'English (UK)', flag: '🇬🇧', region: 'GB', rtl: false },
  'en-AU': { code: 'en-AU', name: 'English (AU)', flag: '🇦🇺', region: 'AU', rtl: false },
  
  // Spanish variants (CRITICAL - very different between regions)
  'es': { code: 'es', name: 'Español (España)', flag: '🇪🇸', region: 'ES', rtl: false },
  'es-MX': { code: 'es-MX', name: 'Español (México)', flag: '🇲🇽', region: 'MX', rtl: false },
  'es-AR': { code: 'es-AR', name: 'Español (Argentina)', flag: '🇦🇷', region: 'AR', rtl: false },
  
  // Portuguese variants (CRITICAL - Brazilian vs European)
  'pt': { code: 'pt', name: 'Português (Portugal)', flag: '🇵🇹', region: 'PT', rtl: false },
  'pt-BR': { code: 'pt-BR', name: 'Português (Brasil)', flag: '🇧🇷', region: 'BR', rtl: false },
  
  // Chinese variants (CRITICAL - Simplified vs Traditional)
  'zh-CN': { code: 'zh-CN', name: '简体中文', flag: '🇨🇳', region: 'CN', rtl: false },
  'zh-TW': { code: 'zh-TW', name: '繁體中文', flag: '🇹🇼', region: 'TW', rtl: false },
  'zh-HK': { code: 'zh-HK', name: '繁體中文 (香港)', flag: '🇭🇰', region: 'HK', rtl: false },
  
  // French variants
  'fr': { code: 'fr', name: 'Français (France)', flag: '🇫🇷', region: 'FR', rtl: false },
  'fr-CA': { code: 'fr-CA', name: 'Français (Canada)', flag: '🇨🇦', region: 'CA', rtl: false },
  
  // German variants
  'de': { code: 'de', name: 'Deutsch (Deutschland)', flag: '🇩🇪', region: 'DE', rtl: false },
  'de-AT': { code: 'de-AT', name: 'Deutsch (Österreich)', flag: '🇦🇹', region: 'AT', rtl: false },
  'de-CH': { code: 'de-CH', name: 'Deutsch (Schweiz)', flag: '🇨🇭', region: 'CH', rtl: false },
  
  // Italian
  'it': { code: 'it', name: 'Italiano', flag: '🇮🇹', region: 'IT', rtl: false },
  
  // Japanese
  'ja': { code: 'ja', name: '日本語', flag: '🇯🇵', region: 'JP', rtl: false },
  
  // Korean
  'ko': { code: 'ko', name: '한국어', flag: '🇰🇷', region: 'KR', rtl: false },
  
  // Russian
  'ru': { code: 'ru', name: 'Русский', flag: '🇷🇺', region: 'RU', rtl: false },
  
  // Arabic (RTL support)
  'ar': { code: 'ar', name: 'العربية', flag: '🇸🇦', region: 'SA', rtl: true },
  
  // Hindi
  'hi': { code: 'hi', name: 'हिन्दी', flag: '🇮🇳', region: 'IN', rtl: false },
  
  // Dutch
  'nl': { code: 'nl', name: 'Nederlands', flag: '🇳🇱', region: 'NL', rtl: false },
  
  // Swedish
  'sv': { code: 'sv', name: 'Svenska', flag: '🇸🇪', region: 'SE', rtl: false }
};

// Translation quality indicators
export const TRANSLATION_STATUS = {
  COMPLETE: 'complete',        // 100% translated, reviewed
  PARTIAL: 'partial',          // 50-99% translated
  DRAFT: 'draft',             // <50% translated
  NEEDS_REVIEW: 'needs_review', // Translated but needs native review
  MACHINE: 'machine',          // Machine translated (needs human review)
  OUTDATED: 'outdated'        // Needs updating
};

// I18n Context with quality tracking
const I18nContext = createContext({
  language: 'en',
  setLanguage: () => {},
  t: (key) => key,
  languages: LANGUAGES,
  getTranslationStatus: () => {},
  reportIssue: () => {}
});

// Translation cache with metadata
let translationCache = {};
let translationMetadata = {};

// Browser language detection with regional fallback
const detectBrowserLanguage = () => {
  const browserLang = navigator.language || navigator.languages?.[0] || 'en';
  
  // Try exact match first
  if (LANGUAGES[browserLang]) {
    return browserLang;
  }
  
  // Try base language (e.g., 'en' from 'en-US')
  const baseLang = browserLang.split('-')[0];
  if (LANGUAGES[baseLang]) {
    return baseLang;
  }
  
  // Fallback to English
  return 'en';
};

// Load translation with quality metadata
const loadTranslations = async (language) => {
  if (translationCache[language]) {
    return translationCache[language];
  }

  try {
    // Load main translation file
    const response = await fetch(`/i18n/${language}.json`);
    if (response.ok) {
      const translations = await response.json();
      translationCache[language] = translations;
      
      // Load metadata if available
      try {
        const metaResponse = await fetch(`/i18n/${language}.meta.json`);
        if (metaResponse.ok) {
          translationMetadata[language] = await metaResponse.json();
        }
      } catch (metaError) {
        console.log(`No metadata found for ${language}`);
      }
      
      return translations;
    }
  } catch (error) {
    console.warn(`Failed to load translations for ${language}:`, error);
  }

  // Fallback to English if loading fails
  if (language !== 'en') {
    return loadTranslations('en');
  }

  return {};
};

// Enhanced I18n Provider with quality tracking
export function I18nProvider({ children }) {
  const [language, setLanguageState] = useState('en');
  const [translations, setTranslations] = useState({});
  const [isLoading, setIsLoading] = useState(true);
  const [reportedIssues, setReportedIssues] = useState(new Set());

  // Auto-detect browser language on first load
  useEffect(() => {
    const savedLanguage = localStorage.getItem('catchat_language');
    const detectedLanguage = savedLanguage || detectBrowserLanguage();
    setLanguageState(detectedLanguage);
    loadLanguageTranslations(detectedLanguage);
  }, []);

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

  const setLanguage = async (newLanguage) => {
    if (newLanguage === language) return;
    
    setLanguageState(newLanguage);
    localStorage.setItem('catchat_language', newLanguage);
    await loadLanguageTranslations(newLanguage);
  };

  // Enhanced translation function with quality tracking
  const t = (key, params = {}) => {
    if (!key) return '';
    
    let translation = translations[key];
    let isFromFallback = false;
    
    // If translation not found, try English fallback
    if (!translation && language !== 'en') {
      translation = translationCache.en?.[key];
      isFromFallback = true;
    }
    
    // If still not found, return the key and log for improvement
    if (!translation) {
      console.warn(`🌍 Translation missing: "${key}" for language "${language}"`);
      // Could send to analytics here
      return key;
    }

    // Log fallback usage for quality improvement
    if (isFromFallback && !reportedIssues.has(`${language}:${key}`)) {
      console.info(`🌍 Using fallback translation for "${key}" in "${language}"`);
      setReportedIssues(prev => new Set([...prev, `${language}:${key}`]));
    }

    // Replace parameters in translation
    if (Object.keys(params).length > 0) {
      return translation.replace(/\{\{(\w+)\}\}/g, (match, param) => {
        return params[param] || match;
      });
    }

    return translation;
  };

  // Get translation status for quality dashboard
  const getTranslationStatus = (lang) => {
    const metadata = translationMetadata[lang];
    return metadata?.status || TRANSLATION_STATUS.DRAFT;
  };

  // Report translation issues
  const reportIssue = (key, issue, suggestion = '') => {
    const report = {
      language,
      key,
      issue,
      suggestion,
      timestamp: new Date().toISOString(),
      userAgent: navigator.userAgent,
      url: window.location.href
    };
    
    console.log('🌍 Translation issue reported:', report);
    
    // In production, send to your analytics/feedback system
    // await fetch('/api/translation-feedback', {
    //   method: 'POST',
    //   body: JSON.stringify(report)
    // });
  };

  const value = {
    language,
    setLanguage,
    t,
    languages: LANGUAGES,
    isLoading,
    getTranslationStatus,
    reportIssue
  };

  return (
    <I18nContext.Provider value={value}>
      {children}
    </I18nContext.Provider>
  );
}

// Enhanced hook
export function useI18n() {
  const context = useContext(I18nContext);
  if (!context) {
    throw new Error('useI18n must be used within an I18nProvider');
  }
  return context;
}

// Professional Language Selector with regional variants
export function LanguageSelector({ style = {}, showRegions = true }) {
  const { language, setLanguage, languages, getTranslationStatus } = useI18n();
  const [isOpen, setIsOpen] = useState(false);

  const groupedLanguages = Object.entries(languages).reduce((groups, [code, lang]) => {
    const baseLang = code.split('-')[0];
    if (!groups[baseLang]) groups[baseLang] = [];
    groups[baseLang].push([code, lang]);
    return groups;
  }, {});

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
          transition: 'all 0.2s',
          direction: languages[language]?.rtl ? 'rtl' : 'ltr'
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
          maxHeight: '300px',
          overflowY: 'auto'
        }}>
          {Object.entries(groupedLanguages).map(([baseLang, variants]) => (
            <div key={baseLang}>
              {variants.map(([code, lang]) => {
                const status = getTranslationStatus(code);
                const isComplete = status === TRANSLATION_STATUS.COMPLETE;
                
                return (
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
                      transition: 'background-color 0.2s',
                      opacity: isComplete ? 1 : 0.7
                    }}
                  >
                    <span>{lang.flag}</span>
                    <span style={{ flex: 1 }}>{lang.name}</span>
                    {!isComplete && (
                      <span style={{ 
                        fontSize: '0.75rem', 
                        color: '#f59e0b',
                        fontWeight: 'bold'
                      }}>
                        BETA
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// Translation Quality Dashboard Component
export function TranslationQualityDashboard() {
  const { languages, getTranslationStatus } = useI18n();
  
  return (
    <div style={{ padding: '1rem', background: '#f9fafb', borderRadius: '0.5rem' }}>
      <h3 style={{ marginBottom: '1rem', fontWeight: '600' }}>🌍 Translation Quality</h3>
      <div style={{ display: 'grid', gap: '0.5rem' }}>
        {Object.entries(languages).map(([code, lang]) => {
          const status = getTranslationStatus(code);
          const statusColor = {
            [TRANSLATION_STATUS.COMPLETE]: '#10b981',
            [TRANSLATION_STATUS.PARTIAL]: '#f59e0b', 
            [TRANSLATION_STATUS.DRAFT]: '#ef4444',
            [TRANSLATION_STATUS.NEEDS_REVIEW]: '#8b5cf6',
            [TRANSLATION_STATUS.MACHINE]: '#f97316',
            [TRANSLATION_STATUS.OUTDATED]: '#6b7280'
          }[status] || '#6b7280';
          
          return (
            <div key={code} style={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: '0.5rem',
              padding: '0.5rem',
              background: 'white',
              borderRadius: '0.25rem'
            }}>
              <span>{lang.flag}</span>
              <span style={{ flex: 1, fontSize: '0.875rem' }}>{lang.name}</span>
              <span style={{ 
                padding: '0.25rem 0.5rem',
                background: statusColor,
                color: 'white',
                borderRadius: '0.25rem',
                fontSize: '0.75rem',
                fontWeight: '600'
              }}>
                {status.toUpperCase()}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
