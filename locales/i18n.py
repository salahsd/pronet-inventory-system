# -*- coding: utf-8 -*-
"""
PRONET - Internationalization (i18n) Module
نظام تعدد اللغات
"""

import json
import os
from config import LOCALES_DIR, DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES


class I18n:
    """
    Internationalization manager for PRONET.
    Supports Arabic (ar), French (fr), and English (en).
    
    Usage:
        i18n = I18n()
        i18n.set_language("ar")
        text = i18n.t("login.title")  # Returns "تسجيل الدخول"
    """

    _instance = None

    def __new__(cls):
        """Singleton pattern to ensure one instance across the app."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._current_language = DEFAULT_LANGUAGE
        self._translations = {}
        self._observers = []  # UI components that need to update on language change
        self._load_all_languages()

    def _load_all_languages(self):
        """Load all translation files from locales directory."""
        for lang_code in SUPPORTED_LANGUAGES:
            file_path = os.path.join(LOCALES_DIR, f"{lang_code}.json")
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    self._translations[lang_code] = json.load(f)
            else:
                print(f"[WARNING] Translation file not found: {file_path}")
                self._translations[lang_code] = {}

    def set_language(self, lang_code: str):
        """
        Change the current language and notify all observers.
        
        Args:
            lang_code: Language code ('ar', 'fr', or 'en')
        """
        if lang_code not in SUPPORTED_LANGUAGES:
            print(f"[WARNING] Unsupported language: {lang_code}")
            return
        
        self._current_language = lang_code
        self._notify_observers()

    def get_language(self) -> str:
        """Get the current language code."""
        return self._current_language

    def get_direction(self) -> str:
        """Get text direction for current language ('rtl' or 'ltr')."""
        return SUPPORTED_LANGUAGES[self._current_language]["direction"]

    def is_rtl(self) -> bool:
        """Check if current language is right-to-left."""
        return self.get_direction() == "rtl"

    def get_language_name(self, lang_code: str = None) -> str:
        """Get the display name of a language."""
        code = lang_code or self._current_language
        return SUPPORTED_LANGUAGES.get(code, {}).get("name", code)

    def get_flag(self, lang_code: str = None) -> str:
        """Get the flag emoji for a language."""
        code = lang_code or self._current_language
        return SUPPORTED_LANGUAGES.get(code, {}).get("flag", "")

    def t(self, key: str, **kwargs) -> str:
        """
        Translate a key to the current language.
        
        Supports nested keys with dot notation: 'section.key'
        Supports string formatting with kwargs: t('dashboard.welcome_msg', name='Ahmed')
        
        Args:
            key: Translation key (e.g., 'login.title')
            **kwargs: Format parameters
            
        Returns:
            Translated string, or the key itself if not found
        """
        translations = self._translations.get(self._current_language, {})
        
        # Support nested keys (e.g., "login.title")
        parts = key.split(".")
        value = translations
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                value = None
                break
        
        if value is None:
            # Fallback to English, then return the key
            en_translations = self._translations.get("en", {})
            value = en_translations
            for part in parts:
                if isinstance(value, dict):
                    value = value.get(part)
                else:
                    value = None
                    break
            
            if value is None:
                return key

        # Apply string formatting if kwargs provided
        if kwargs and isinstance(value, str):
            try:
                value = value.format(**kwargs)
            except (KeyError, IndexError):
                pass

        return value

    def register_observer(self, observer):
        """
        Register a UI component to be notified when language changes.
        The observer must have an 'update_language()' method.
        """
        if observer not in self._observers:
            self._observers.append(observer)

    def unregister_observer(self, observer):
        """Unregister a UI component from language change notifications."""
        if observer in self._observers:
            self._observers.remove(observer)

    def _notify_observers(self):
        """Notify all registered observers about language change."""
        for observer in self._observers[:]:  # Copy list to avoid modification during iteration
            try:
                if hasattr(observer, 'update_language'):
                    observer.update_language()
            except Exception as e:
                print(f"[WARNING] Failed to notify observer: {e}")
                # Remove dead observers
                self._observers.remove(observer)


# Global instance for easy access
i18n = I18n()


def t(key: str, **kwargs) -> str:
    """
    Shortcut function for translations.
    
    Usage:
        from locales.i18n import t
        label = t('login.title')
    """
    return i18n.t(key, **kwargs)
