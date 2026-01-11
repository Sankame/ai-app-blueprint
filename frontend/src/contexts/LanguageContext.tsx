'use client'

import { createContext, useContext, useState, useEffect, ReactNode } from 'react'

type Language = 'ja' | 'en'

interface LanguageContextType {
  language: Language
  setLanguage: (lang: Language) => void
  t: (key: string) => string
  isReady: boolean
}

const translations = {
  ja: {
    login: 'ログイン',
    logout: 'ログアウト',
    newChat: '新しいチャット',
    creating: '作成中...',
    messagesCount: '件のメッセージ',
    enterMessage: 'メッセージを入力してください...',
    send: '送信',
    chat: 'LLM',
    clear: 'クリア',
    startChatMessage: 'メッセージを入力してチャットを開始してください',
    aiThinking: 'AI が考えています... (最大2分程度かかる場合があります)',
    errorOccurred: 'エラーが発生しました',
    requestTimeout: 'リクエストがタイムアウトしました。もう一度お試しください。',
    serverError: 'サーバーエラーが発生しました。しばらく待ってからお試しください。',
    errorPrefix: 'エラー: ',
    appDescription: 'AIもAPIも、定額で。',
    authError: '認証エラー',
    authErrorMessage: '認証中にエラーが発生しました',
    tryLoginAgain: '再度ログインを試す',
    loginSuccess: 'ログイン成功',
    appSubDescription: 'オープンソースLLMが低コスト＆定額で利用できます。',
    signInRequired: 'ログインが必要',
    delete: '削除',
    deleteConfirm: 'このチャットを削除してもよろしいですか？',
    sessionExpired: 'セッションの有効期限が切れました。続行するには再度ログインしてください。',
    settings: '設定',
    backToChat: '← チャットに戻る',
    useCases: '活用事例',
    aiderIntegration: 'Aider連携ガイド',
    apiKeys: 'APIキー',
    apiKeysDescription: 'APIキーを作成して開発者APIにアクセスできます。これらのキーを使用してLLMサービスをアプリケーションに統合してください。',
    apiEndpoint: 'APIエンドポイント',
    exampleRequest: 'リクエスト例',
    createNewApiKey: '新しいAPIキーを作成',
    apiKeyName: 'APIキー名',
    create: '作成',
    apiKeyCreated: 'APIキーが作成されました！',
    copyMessage: 'このキーを今すぐコピーしてください。再度表示することはできません。',
    copyToClipboard: 'クリップボードにコピー',
    copiedToClipboard: 'クリップボードにコピーしました！',
    yourApiKeys: 'あなたのAPIキー',
    loading: '読み込み中...',
    noApiKeys: 'まだAPIキーが作成されていません。',
    created: '作成日',
    lastUsed: '最終使用',
    deleteApiKeyConfirm: 'このAPIキーを削除してもよろしいですか？',
    failedToCreateApiKey: 'APIキーの作成に失敗しました',
    failedToDeleteApiKey: 'APIキーの削除に失敗しました',
    api: 'API',
    plan: 'プラン',
    terms: '利用規約',
    privacy: 'プライバシーポリシー',
    userInfo: 'ユーザー情報',
    contractStatus: '契約状態',
    name: '名前',
    email: 'メール',
    status: 'ステータス',
    stripeId: 'Stripe ID',
    planInfoError: 'プラン情報の取得に失敗しました',
    // Terms of Service
    termsTitle: '利用規約',
    termsLastUpdated: '最終更新日',
    termsAgreement: 'サービス利用規約への同意',
    termsAgreementText: '本サービスをご利用いただくことで、以下の利用規約に同意したものとみなします。',
    termsChanges: '利用規約の変更',
    termsChangesText: '当社は、必要に応じて本利用規約を変更することがあります。変更後の利用規約は、本サイトに掲載された時点で効力を生じるものとします。',
    termsDisclaimer: '免責事項',
    termsDisclaimerText: '当社は、本サービスの利用により生じた損害について、一切の責任を負いません。',
    termsProhibited: '禁止事項',
    termsProhibitedText: '利用者は、システムに危害を加えるような悪意のある使い方をしてはいけません。',
    termsBeta: 'ベータ版サービスについて',
    termsBetaText: '本サービスは低コストでベータ版として提供されており、システムのパフォーマンスはベストエフォートとさせていただきます。SLA（サービス品質保証）は提供いたしません。',
    termsCustomerInput: '顧客入力と生成物の権利・取り扱い',
    termsCustomerInputText: 'ユーザーが提供した入力内容（プロンプト等）に対し、本サービスは非独占的・無償・サブライセンス可能なライセンスを取得し、サービス提供のために処理します。出力コンテンツ（生成結果）については、同様に本サービスが改善・分析・新サービス開発のために使用することがあります。',
    termsOriginality: '生成物の独自性・保証の否認',
    termsOriginalityText: '出力が常にオリジナルであるとは限らず、他ユーザーと似通った結果になる可能性があります。サービスと出力は「現状提供（as-is）」での提供であり、いかなる保証も行いません。',
    termsAccount: 'アカウント管理・セキュリティ',
    termsAccountText: 'ユーザーはアカウント情報の適切な管理（共有禁止・強固なパスワードの使用など）を義務付けられ、変更があれば更新する責任があります。',
    termsPayment: '料金・支払条件',
    termsPaymentText: '利用はクレジットや課金を通じた使用が前提です。税金負担や決済処理はユーザーの責任であり、決済プロバイダーによる処理に関して本サービスは責任を負いません。',
    termsSuspension: 'サービスの停止・利用制限と解約',
    termsSuspensionText: '不正利用や法令違反などがあった場合、即時停止・制限でき、運営側の判断で解約も可能とします。ユーザー側からも書面による通知により解除できます。',
    termsLiability: '免責・賠償・責任制限',
    termsLiabilityText: 'ユーザーは自身の入力内容や違反行為に起因する損害について、本サービスや関係者を免責・補償する義務があります。サービスには瑕疵担保や特定目的への適合性など一切の保証がなく、責任は最大でユーザーが過去12ヶ月に支払った金額に限定されます。',
    termsDispute: '紛争解決',
    termsDisputeText: 'クラスアクション等ではなく、個別仲裁によって紛争を解決するものとします。',
    // Privacy Policy
    privacyTitle: 'プライバシーポリシー',
    privacyLastUpdated: '最終更新日',
    privacyDataHandling: 'データの取り扱いについて',
    privacyDataHandlingText: 'ユーザーの入力内容や生成された出力を恒久的に保存したり、第三者と共有することはありません。ただし、サービスの改善や不正利用防止のために、一時的に処理・分析されることがあります。',
    privacyContentOwnership: '生成コンテンツのプライバシーと所有権',
    privacyContentOwnershipText: '生成されたテキスト、画像、音声などのコンテンツはすべてユーザーの所有物です。商用利用も可能で、クレジット（帰属表示）は不要です。',
    privacyPersonalInfo: '個人情報の収集について',
    privacyPersonalInfoText: 'Google OAuth連携により以下の情報を収集します：名前、メールアドレス、プロフィール画像（任意）。その他、利用状況データ（アクセス日時、使用機能等）やCookie情報を収集します。',
    privacyThirdParty: '第三者サービス連携',
    privacyThirdPartyText: 'Google OAuth（認証のためのみ使用）、決済サービス（課金処理のためのみ使用）等の第三者サービスと連携しています。',
    privacyCookies: 'Cookie使用について',
    privacyCookiesText: 'サービスの機能向上とユーザー体験の改善のためにCookieを使用しています。',
    privacyChanges: 'プライバシーポリシーの変更',
    privacyChangesText: '本プライバシーポリシーは必要に応じて変更されることがあります。変更後のポリシーは本サイトに掲載された時点で効力を生じます。',
    privacyContact: 'お問い合わせ',
    privacyContactText: '本プライバシーポリシーについてご質問やご意見がございましたら、下記までご連絡ください：',
    // Maintenance Popup
    maintenanceTitle: 'リニューアル作業中のお知らせ',
    maintenanceMessage: '現在、サービスのリニューアル作業を行っております。',
    maintenanceReopenDate: '2025年11月に再開予定です。',
    maintenanceApology: 'ご不便をおかけいたしますが、何卒ご理解のほどよろしくお願いいたします。',
    maintenanceDontShowAgain: '次から表示しない',
    close: '閉じる',
  },
  en: {
    login: 'Login',
    logout: 'Logout',
    newChat: 'New Chat',
    creating: 'Creating...',
    messagesCount: ' messages',
    enterMessage: 'Enter your message...',
    send: 'Send',
    chat: 'LLM',
    clear: 'Clear',
    startChatMessage: 'Enter a message to start chatting',
    aiThinking: 'AI is thinking... (may take up to 2 minutes)',
    errorOccurred: 'An error occurred',
    requestTimeout: 'Request timed out. Please try again.',
    serverError: 'Server error occurred. Please try again later.',
    errorPrefix: 'Error: ',
    appDescription: 'AI and API, flat rate.',
    authError: 'Authentication Error',
    authErrorMessage: 'An error occurred during authentication',
    tryLoginAgain: 'Try logging in again',
    loginSuccess: 'Login Successful',
    appSubDescription: 'Open-source LLM available at low cost & flat rate.',
    signInRequired: 'Sign In Required',
    delete: 'Delete',
    deleteConfirm: 'Are you sure you want to delete this chat?',
    sessionExpired: 'Your session has expired. Please log in again to continue.',
    settings: 'Settings',
    backToChat: '← Back to Chat',
    useCases: 'Use Cases',
    aiderIntegration: 'Aider Integration Guide',
    apiKeys: 'API Keys',
    apiKeysDescription: 'Create API keys to access our developer API. Use these keys to integrate our LLM services into your applications.',
    apiEndpoint: 'API Endpoint',
    exampleRequest: 'Example Request',
    createNewApiKey: 'Create New API Key',
    apiKeyName: 'API Key Name',
    create: 'Create',
    apiKeyCreated: 'API Key Created!',
    copyMessage: 'Please copy this key now. You won\'t be able to see it again.',
    copyToClipboard: 'Copy to clipboard',
    copiedToClipboard: 'Copied to clipboard!',
    yourApiKeys: 'Your API Keys',
    loading: 'Loading...',
    noApiKeys: 'No API keys created yet.',
    created: 'Created',
    lastUsed: 'Last used',
    deleteApiKeyConfirm: 'Are you sure you want to delete this API key?',
    failedToCreateApiKey: 'Failed to create API key',
    failedToDeleteApiKey: 'Failed to delete API key',
    api: 'API',
    plan: 'Plan',
    terms: 'Terms of Service',
    privacy: 'Privacy Policy',
    userInfo: 'User Information',
    contractStatus: 'Contract Status',
    name: 'Name',
    email: 'Email',
    status: 'Status',
    stripeId: 'Stripe ID',
    planInfoError: 'Failed to fetch plan information',
    // Terms of Service
    termsTitle: 'Terms of Service',
    termsLastUpdated: 'Last Updated',
    termsAgreement: 'Agreement to Terms of Service',
    termsAgreementText: 'By using this service, you agree to the following terms of service.',
    termsChanges: 'Changes to Terms',
    termsChangesText: 'We may modify these terms as necessary. Modified terms will take effect when posted on this site.',
    termsDisclaimer: 'Disclaimer',
    termsDisclaimerText: 'We assume no responsibility for any damages arising from the use of this service.',
    termsProhibited: 'Prohibited Activities',
    termsProhibitedText: 'Users must not engage in malicious activities that could harm the system.',
    termsBeta: 'Beta Service',
    termsBetaText: 'This service is provided as a low-cost beta version. System performance is best-effort, and we do not provide SLA (Service Level Agreement).',
    termsCustomerInput: 'Customer Input and Output Content Rights',
    termsCustomerInputText: 'For input content (prompts, etc.) provided by users, this service obtains a non-exclusive, royalty-free, sublicensable license to process for service provision. Output content (generated results) may similarly be used by this service for improvement, analysis, and new service development.',
    termsOriginality: 'Originality and Warranty Disclaimer for Generated Content',
    termsOriginalityText: 'Output is not always guaranteed to be original and may be similar to results from other users. The service and output are provided "as-is" without any warranties.',
    termsAccount: 'Account Management and Security',
    termsAccountText: 'Users are obligated to properly manage account information (prohibition of sharing, use of strong passwords, etc.) and are responsible for updating information when changes occur.',
    termsPayment: 'Fees and Payment Terms',
    termsPaymentText: 'Usage is based on credits and billing. Tax burden and payment processing are the user\'s responsibility, and this service assumes no responsibility for payment provider processing.',
    termsSuspension: 'Service Suspension, Usage Restrictions, and Termination',
    termsSuspensionText: 'In cases of unauthorized use or legal violations, immediate suspension and restrictions are possible, and termination is possible at the operator\'s discretion. Users may also terminate by written notice.',
    termsLiability: 'Disclaimer, Compensation, and Liability Limitation',
    termsLiabilityText: 'Users are obligated to indemnify and hold harmless this service and related parties for damages arising from their input content or violations. The service provides no warranties including defect warranties or fitness for particular purposes, and liability is limited to the maximum amount paid by the user in the past 12 months.',
    termsDispute: 'Dispute Resolution',
    termsDisputeText: 'Disputes shall be resolved through individual arbitration, not class actions.',
    // Privacy Policy
    privacyTitle: 'Privacy Policy',
    privacyLastUpdated: 'Last Updated',
    privacyDataHandling: 'Data Handling',
    privacyDataHandlingText: 'We do not permanently store user input content or generated output, nor do we share it with third parties. However, it may be temporarily processed and analyzed for service improvement and fraud prevention.',
    privacyContentOwnership: 'Generated Content Privacy and Ownership',
    privacyContentOwnershipText: 'All generated content including text, images, and audio belongs to the user. Commercial use is permitted and no credit attribution is required.',
    privacyPersonalInfo: 'Personal Information Collection',
    privacyPersonalInfoText: 'We collect the following information through Google OAuth integration: name, email address, profile image (optional). We also collect usage data (access times, features used, etc.) and cookie information.',
    privacyThirdParty: 'Third-Party Service Integration',
    privacyThirdPartyText: 'We integrate with third-party services including Google OAuth (for authentication only) and payment services (for billing processing only).',
    privacyCookies: 'Cookie Usage',
    privacyCookiesText: 'We use cookies to improve service functionality and user experience.',
    privacyChanges: 'Privacy Policy Changes',
    privacyChangesText: 'This privacy policy may be changed as necessary. Modified policies will take effect when posted on this site.',
    privacyContact: 'Contact Us',
    privacyContactText: 'If you have questions or comments about this Privacy Policy, please contact us at:',
    // Maintenance Popup
    maintenanceTitle: 'Maintenance Notice',
    maintenanceMessage: 'We are currently performing service renewal work.',
    maintenanceReopenDate: 'Scheduled to reopen in November 2025.',
    maintenanceApology: 'We apologize for any inconvenience and appreciate your understanding.',
    maintenanceDontShowAgain: "Don't show again",
    close: 'Close',
  }
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined)

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>('ja')
  const [isReady, setIsReady] = useState(false)

  useEffect(() => {
    const saved = localStorage.getItem('language') as Language
    if (saved && (saved === 'ja' || saved === 'en')) {
      setLanguageState(saved)
    }
    setIsReady(true)
  }, [])

  const setLanguage = (lang: Language) => {
    setLanguageState(lang)
    localStorage.setItem('language', lang)
  }

  const t = (key: string): string => {
    return translations[language][key as keyof typeof translations['ja']] || key
  }

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t, isReady }}>
      {children}
    </LanguageContext.Provider>
  )
}

export function useLanguage() {
  const context = useContext(LanguageContext)
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider')
  }
  return context
}
