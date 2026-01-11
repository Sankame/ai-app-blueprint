'use client';

import { useState, useEffect } from 'react';
import { useLanguage } from '@/contexts/LanguageContext';

export default function MaintenancePopup() {
  const [isVisible, setIsVisible] = useState(false);
  const [dontShowAgain, setDontShowAgain] = useState(false);
  const { t } = useLanguage();

  useEffect(() => {
    const checkMaintenancePopup = async () => {
      // localStorageで非表示フラグをチェック
      const hidePopup = localStorage.getItem('hideMaintenancePopup');
      if (hidePopup === 'true') {
        return;
      }

      // バックエンドから表示設定を取得
      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL;
        const response = await fetch(`${apiUrl}/api/v1/config/maintenance`);
        const data = await response.json();
        
        if (data.show_popup) {
          setIsVisible(true);
        }
      } catch (error) {
        console.error('Failed to fetch maintenance config:', error);
      }
    };

    checkMaintenancePopup();
  }, []);

  const handleClose = () => {
    if (dontShowAgain) {
      localStorage.setItem('hideMaintenancePopup', 'true');
    }
    setIsVisible(false);
  };

  if (!isVisible) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4 shadow-xl">
        <h2 className="text-xl font-bold mb-4 text-gray-800">
          {t('maintenanceTitle')}
        </h2>
        <p className="text-gray-600 mb-6">
          {t('maintenanceMessage')}<br />
          <span className="font-semibold">{t('maintenanceReopenDate')}</span><br />
          {t('maintenanceApology')}
        </p>
        
        <div className="mb-4">
          <label className="flex items-center cursor-pointer">
            <input
              type="checkbox"
              checked={dontShowAgain}
              onChange={(e) => setDontShowAgain(e.target.checked)}
              className="mr-2 w-4 h-4"
            />
            <span className="text-sm text-gray-600">{t('maintenanceDontShowAgain')}</span>
          </label>
        </div>

        <button
          onClick={handleClose}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 transition-colors"
        >
          {t('close')}
        </button>
      </div>
    </div>
  );
}
