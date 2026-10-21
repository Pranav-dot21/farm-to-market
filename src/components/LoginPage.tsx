import {post,ApiError} from '../lib/api';
import WeatherAlerts from './features/WeatherAlerts';
import CropLogo from './CropLogo';
import {FarmingWelcome,GovernmentResources} from './FarmingWelcome';
import { useState } from 'react';
import { Sun, Moon, Languages, ChevronDown, Sprout } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useLanguage } from '../context/LanguageContext';
import { languages, languageNames, type Language } from '../context/translations';
import { Account } from '../context/UserContext';

interface LoginPageProps {
  onLogin: (user: Account) => void;
}

export default function LoginPage({ onLogin }: LoginPageProps) {
  const [isSignup, setIsSignup] = useState(false);
  const { theme, toggleTheme } = useTheme();
  const { language, setLanguage, t } = useLanguage();
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    const formData = new FormData(e.target as HTMLFormElement);
    const data = Object.fromEntries(formData.entries());

    try {
      const endpoint = isSignup ? '/api/signup' : '/api/login';
      const result = await post(endpoint.replace(/^\/api/, ''), data);

      if (isSignup) {
        alert(t('accountCreated'));
        setIsSignup(false);
      } else {
        onLogin(result.user);
      }
    } catch (err: any) {
      setError(err instanceof ApiError ? err.status===401?'invalidLogin':err.status===409?'emailExists':err.code==='databaseUnavailable'?'databaseUnavailable':err.status===503?'serviceUnavailable':'error' : 'serviceUnavailable');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page min-h-screen flex items-center justify-center bg-gradient-to-br from-green-50 to-emerald-100 dark:from-black dark:to-gray-900 transition-colors duration-300">
      <div className="login-controls">
        <button
          aria-label={t('darkMode')} onClick={toggleTheme}
          className="p-3 rounded-full bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm shadow-lg hover:shadow-xl transition-all duration-300 hover:scale-110"
        >
          {theme === 'light' ? (
            <Moon className="w-5 h-5 text-gray-700" />
          ) : (
            <Sun className="w-5 h-5 text-yellow-400" />
          )}
        </button>
        <div className="login-language-select">
          <Languages className="login-language-icon" aria-hidden="true" />
          <select aria-label={t('language')} value={language}
            onChange={(event) => setLanguage(event.target.value as Language)}>
            {languages.map((code, index) => (
              <option key={code} value={code} lang={code}>{languageNames[index]}</option>
            ))}
          </select>
          <ChevronDown className="login-language-arrow" aria-hidden="true" />
        </div>
      </div>

      <div className="login-layout">
        <FarmingWelcome/>
      <div className="login-form-wrap">
        <div className="login-form-card">
          <div className="flex justify-center mb-8">
            <div className="crop-brand-icon">
              <CropLogo size={64}/>
            </div>
          </div>

          <h1 className="text-3xl font-bold text-center mb-2 text-gray-800 dark:text-white">
            Farm to Market
          </h1>
          <p className="text-center text-gray-600 dark:text-gray-400 mb-8">
            {t('tagline')}
          </p>

          <div className="flex gap-2 mb-6">
            <button
              onClick={() => setIsSignup(false)}
              className={`flex-1 py-3 rounded-xl font-semibold transition-all duration-300 ${!isSignup
                  ? 'bg-gradient-to-r from-green-500 to-emerald-600 text-white shadow-lg'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400'
                }`}
            >
              {t('login')}
            </button>
            <button
              onClick={() => setIsSignup(true)}
              className={`flex-1 py-3 rounded-xl font-semibold transition-all duration-300 ${isSignup
                  ? 'bg-gradient-to-r from-green-500 to-emerald-600 text-white shadow-lg'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400'
                }`}
            >
              {t('signup')}
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div role="alert" className="p-3 text-sm text-red-500 bg-red-100 dark:bg-red-900/30 rounded-lg">
                {t(error)}
              </div>
            )}
            {isSignup && (
              <>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    {t('name')}
                  </label>
                  <input
                    name="name" aria-label={t('name')}
                    type="text"
                    required
                    className="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition-all"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    {t('phone')}
                  </label>
                  <input
                    name="phone" aria-label={t('phone')}
                    type="tel"
                    required
                    className="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition-all"
                  />
                </div>
              </>
            )}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                {t('email')}
              </label>
              <input
                name="email" aria-label={t('email')}
                type="email"
                required
                className="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition-all"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                {t('password')}
              </label>
              <input
                name="password" aria-label={t('password')}
                type="password" minLength={isSignup ? 8 : undefined}
                required
                className="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition-all"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-4 rounded-xl bg-gradient-to-r from-green-500 to-emerald-600 text-white font-semibold shadow-lg hover:shadow-xl hover:scale-[1.02] transition-all duration-300 mt-6 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? '...' : (isSignup ? t('signup') : t('login'))}
            </button>
          </form>
          <details className="mt-6"><summary className="cursor-pointer py-3 font-semibold text-green-700 dark:text-green-300">{t('weather')}</summary><WeatherAlerts/></details>
        </div>
      </div>
      <GovernmentResources/>
      </div>
    </div>
  );
}


