import type { Metadata } from 'next';
import Link from 'next/link';

type Props = {
  params: { lang: 'ja' | 'en' }
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { lang } = params;
  
  const meta = {
    ja: {
      title: 'API使用例：Aiderとの連携 | NorthernBat AI',
      description: 'NorthernBat AIのAPIをAI Agentツール「Aider」から利用する方法を解説。Pythonの仮想環境を使った環境構築から実際の使用方法まで、ステップバイステップで説明します。',
      keywords: 'Aider, AI Agent, API, Python, venv, コーディング支援, LLM, Ollama',
    },
    en: {
      title: 'API Usage Example: Aider Integration | NorthernBat AI',
      description: 'Learn how to use NorthernBat AI API with the AI Agent tool "Aider". Step-by-step guide from environment setup using Python virtual environments to actual usage.',
      keywords: 'Aider, AI Agent, API, Python, venv, coding assistant, LLM, Ollama',
    }
  };

  return {
    title: meta[lang].title,
    description: meta[lang].description,
    keywords: meta[lang].keywords,
    alternates: {
      canonical: `https://ai.northernbat.com/docs/aider/${lang}`,
      languages: {
        'ja': 'https://ai.northernbat.com/docs/aider/ja',
        'en': 'https://ai.northernbat.com/docs/aider/en',
      }
    }
  };
}

const translations = {
  ja: {
    backToTop: 'トップページへ',
    title: 'API使用例：Aiderとの連携',
    subtitle: 'AI Agentツール「Aider」からNorthernBat AIのAPIを利用する方法',
    whatIsAider: 'Aiderとは',
    whatIsAiderContent: 'Aiderは、AIを活用したオープンソースのコーディング支援ツールです。コマンドラインから直接操作でき、プロジェクトのコード全体を理解しながら効率的な開発をサポートします。',
    pointLabel: 'ポイント：',
    pointContent: 'NorthernBat AIのAPIは、OpenAI互換のエンドポイントを提供しているため、Aiderから簡単に利用できます。',
    setup: '環境構築',
    setupStep1: '1. Python仮想環境の準備',
    setupStep1Content: 'Aiderを動かすために、Pythonの仮想環境（venv）を使用します。これにより、システム全体に影響を与えずにパッケージを管理できます。',
    setupStep2: '2. Aiderのインストール',
    importantLabel: '重要：',
    importantContent: '仮想環境は一度作成すれば、どのプロジェクトからでも利用できます。プロジェクトごとに作成する必要はありません。',
    codeSetup1: `# venvパッケージのインストール（Ubuntu/Debian）
apt install python3.10-venv

# 仮想環境の作成（どこでもOK、ここではホームディレクトリを例として使用）
cd ~
python3 -m venv aider-env`,
    codeSetup2: `# 仮想環境を有効化
source ~/aider-env/bin/activate

# Aiderをインストール（初回のみ）
pip install aider-chat`,
    codeUsage: `# 1. 仮想環境を有効化
source ~/aider-env/bin/activate

# 2. 環境変数を設定
export OPENAI_API_BASE=https://ai.northernbat.com/v1
export OPENAI_API_KEY=YOUR_API_KEY

# 3. プロジェクトディレクトリに移動
cd /path/to/your/project

# 4. Aiderを起動
aider --model openai/gpt-oss:20b \\
  --map-tokens 4096 \\
  --max-chat-history-tokens 100000 \\
  --edit-format whole \\
  --no-show-model-warnings \\
  --no-stream`,
    codeExit: `# Aiderを終了
/exit

# 仮想環境を終了
deactivate`,
    usage: '使用方法',
    basicUsage: '基本的な使い方',
    parametersTitle: 'パラメータの説明',
    paramModel: '使用するモデルを指定（例：openai/gpt-oss:20b）',
    paramMapTokens: 'コードマップ用のトークン数',
    paramMaxHistory: 'チャット履歴の最大トークン数',
    paramEditFormat: '編集フォーマット（whole推奨）',
    paramNoStream: 'ストリーミングを無効化',
    exitMethod: '終了方法',
    availableModels: '利用可能なモデル',
    availableModelsContent: 'NorthernBat AIでは、以下のモデルをAiderから利用できます：',
    modelGptOss: '高性能な汎用モデル',
    modelQwen: '軽量で高速なモデル',
    modelGemma: 'バランスの取れたモデル',
    modelNote: '※ 利用可能なモデルの最新情報は、APIドキュメントをご確認ください。',
    faq: 'よくある質問',
    faqQ1: 'Q. 仮想環境はプロジェクトごとに作る必要がありますか？',
    faqA1: 'A. いいえ、必要ありません。仮想環境は',
    faqA1Bold: 'Pythonパッケージの保管場所',
    faqA1After: 'であり、一度作成すれば、どのプロジェクトからでも利用できます。',
    faqQ2: 'Q. ClineやCursorといったAIエージェントツールでは使えませんか？',
    faqA2: 'A. ClineやCursorは大手LLMプロバイダー（OpenAI、Anthropic等）には対応していますが、NorthernBat AIのようなサードパーティのLLMプロバイダーには未対応です。Aiderはカスタムエンドポイントに対応しているため、問題なく利用できます。',
    faqQ3: 'Q. APIキーはどこで取得できますか？',
    faqA3: 'A. ログインした上で、NorthernBat AIの',
    faqA3Link: '設定ページ',
    faqA3After: 'からAPIキーを発行できます。',
    summary: 'まとめ',
    summaryPoint1: 'Python仮想環境を使えば、システムに影響なくAiderを利用可能',
    summaryPoint2: 'OpenAI互換APIなので、環境変数の設定だけで簡単に連携',
    summaryPoint3: '複数のプロジェクトで同じ仮想環境を使い回せる',
    summaryPoint4: '豊富なモデルから用途に応じて選択可能',
  },
  en: {
    backToTop: 'Back to Home',
    title: 'API Usage Example: Aider Integration',
    subtitle: 'How to use NorthernBat AI API with the AI Agent tool "Aider"',
    whatIsAider: 'What is Aider',
    whatIsAiderContent: 'Aider is an open-source AI-powered coding assistant tool. It operates directly from the command line and supports efficient development by understanding your entire project codebase.',
    pointLabel: 'Key Point:',
    pointContent: 'NorthernBat AI provides OpenAI-compatible endpoints, making it easy to use with Aider.',
    setup: 'Environment Setup',
    setupStep1: '1. Prepare Python Virtual Environment',
    setupStep1Content: 'To run Aider, we use Python virtual environments (venv). This allows you to manage packages without affecting your entire system.',
    setupStep2: '2. Install Aider',
    importantLabel: 'Important:',
    importantContent: 'Once created, a virtual environment can be used from any project. You don\'t need to create one for each project.',
    codeSetup1: `# Install venv package (Ubuntu/Debian)
apt install python3.10-venv

# Create virtual environment (can be anywhere, using home directory as an example)
cd ~
python3 -m venv aider-env`,
    codeSetup2: `# Activate virtual environment
source ~/aider-env/bin/activate

# Install Aider (first time only)
pip install aider-chat`,
    codeUsage: `# 1. Activate virtual environment
source ~/aider-env/bin/activate

# 2. Set environment variables
export OPENAI_API_BASE=https://ai.northernbat.com/v1
export OPENAI_API_KEY=YOUR_API_KEY

# 3. Navigate to project directory
cd /path/to/your/project

# 4. Start Aider
aider --model openai/gpt-oss:20b \\
  --map-tokens 4096 \\
  --max-chat-history-tokens 100000 \\
  --edit-format whole \\
  --no-show-model-warnings \\
  --no-stream`,
    codeExit: `# Exit Aider
/exit

# Deactivate virtual environment
deactivate`,
    usage: 'Usage',
    basicUsage: 'Basic Usage',
    parametersTitle: 'Parameter Descriptions',
    paramModel: 'Specify the model to use (e.g., openai/gpt-oss:20b)',
    paramMapTokens: 'Number of tokens for code mapping',
    paramMaxHistory: 'Maximum tokens for chat history',
    paramEditFormat: 'Edit format (whole recommended)',
    paramNoStream: 'Disable streaming',
    exitMethod: 'How to Exit',
    availableModels: 'Available Models',
    availableModelsContent: 'You can use the following models from NorthernBat AI with Aider:',
    modelGptOss: 'High-performance general-purpose model',
    modelQwen: 'Lightweight and fast model',
    modelGemma: 'Well-balanced model',
    modelNote: '* Please check the API documentation for the latest available models.',
    faq: 'Frequently Asked Questions',
    faqQ1: 'Q. Do I need to create a virtual environment for each project?',
    faqA1: 'A. No, you don\'t. A virtual environment is a ',
    faqA1Bold: 'storage location for Python packages',
    faqA1After: ', and once created, it can be used from any project.',
    faqQ2: 'Q. Can I use AI agent tools like Cline or Cursor?',
    faqA2: 'A. While Cline and Cursor support major LLM providers (OpenAI, Anthropic, etc.), they do not support third-party LLM providers like NorthernBat AI. Aider supports custom endpoints, so it works seamlessly with our API.',
    faqQ3: 'Q. Where can I get an API key?',
    faqA3: 'A. After logging in, you can issue an API key from the ',
    faqA3Link: 'settings page',
    faqA3After: ' of NorthernBat AI.',
    summary: 'Summary',
    summaryPoint1: 'Use Python virtual environments to run Aider without affecting your system',
    summaryPoint2: 'Easy integration with just environment variable settings thanks to OpenAI-compatible API',
    summaryPoint3: 'Reuse the same virtual environment across multiple projects',
    summaryPoint4: 'Choose from a variety of models based on your needs',
  }
};

export default function AiderDocsPage({ params }: Props) {
  const { lang } = params;
  const t = translations[lang];

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 py-12">
        <div className="mb-6">
          <Link href="/" className="text-blue-600 hover:underline text-sm">
            ← {t.backToTop}
          </Link>
        </div>

        <article className="bg-white rounded-lg shadow-sm p-8">
          <header className="mb-8 border-b pb-6">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              {t.title}
            </h1>
            <p className="text-lg text-gray-600">
              {t.subtitle}
            </p>
          </header>

          <section className="mb-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">{t.whatIsAider}</h2>
            <p className="text-gray-700 mb-4">
              {t.whatIsAiderContent}
            </p>
            <div className="bg-blue-50 border-l-4 border-blue-500 p-4 mb-4">
              <p className="text-sm text-blue-800">
                <strong>{t.pointLabel}</strong>{t.pointContent}
              </p>
            </div>
          </section>

          <section className="mb-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">{t.setup}</h2>
            
            <h3 className="text-xl font-semibold text-gray-800 mb-3">{t.setupStep1}</h3>
            <p className="text-gray-700 mb-4">
              {t.setupStep1Content}
            </p>
            
            <div className="bg-gray-900 rounded-lg p-4 mb-6 overflow-x-auto">
              <pre className="text-green-400 text-sm">
                <code>{t.codeSetup1}</code>
              </pre>
            </div>

            <h3 className="text-xl font-semibold text-gray-800 mb-3">{t.setupStep2}</h3>
            <div className="bg-gray-900 rounded-lg p-4 mb-6 overflow-x-auto">
              <pre className="text-green-400 text-sm">
                <code>{t.codeSetup2}</code>
              </pre>
            </div>

            <div className="bg-yellow-50 border-l-4 border-yellow-500 p-4 mb-6">
              <p className="text-sm text-yellow-800">
                <strong>{t.importantLabel}</strong>{t.importantContent}
              </p>
            </div>
          </section>

          <section className="mb-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">{t.usage}</h2>
            
            <h3 className="text-xl font-semibold text-gray-800 mb-3">{t.basicUsage}</h3>
            <div className="bg-gray-900 rounded-lg p-4 mb-6 overflow-x-auto">
              <pre className="text-green-400 text-sm">
                <code>{t.codeUsage}</code>
              </pre>
            </div>

            <h3 className="text-xl font-semibold text-gray-800 mb-3">{t.parametersTitle}</h3>
            <div className="overflow-x-auto mb-6">
              <table className="min-w-full bg-white border border-gray-200">
                <thead className="bg-gray-100">
                  <tr>
                    <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 border-b">Parameter</th>
                    <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 border-b">Description</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b font-mono">--model</td>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b">{t.paramModel}</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b font-mono">--map-tokens</td>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b">{t.paramMapTokens}</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b font-mono">--max-chat-history-tokens</td>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b">{t.paramMaxHistory}</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b font-mono">--edit-format</td>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b">{t.paramEditFormat}</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b font-mono">--no-stream</td>
                    <td className="px-4 py-2 text-sm text-gray-700 border-b">{t.paramNoStream}</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <h3 className="text-xl font-semibold text-gray-800 mb-3">{t.exitMethod}</h3>
            <div className="bg-gray-900 rounded-lg p-4 mb-6 overflow-x-auto">
              <pre className="text-green-400 text-sm">
                <code>{t.codeExit}</code>
              </pre>
            </div>
          </section>

          <section className="mb-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">{t.availableModels}</h2>
            <p className="text-gray-700 mb-4">
              {t.availableModelsContent}
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-700 mb-4">
              <li><code className="bg-gray-100 px-2 py-1 rounded">openai/gpt-oss:20b</code> - {t.modelGptOss}</li>
              <li><code className="bg-gray-100 px-2 py-1 rounded">openai/qwen2.5:32b</code> - {t.modelQwen}</li>
              <li><code className="bg-gray-100 px-2 py-1 rounded">openai/gemma2:27b</code> - {t.modelGemma}</li>
            </ul>
            <p className="text-sm text-gray-600">
              {t.modelNote}
            </p>
          </section>

          <section className="mb-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">{t.faq}</h2>
            
            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-2">{t.faqQ1}</h3>
                <p className="text-gray-700">
                  {t.faqA1}<strong>{t.faqA1Bold}</strong>{t.faqA1After}
                </p>
              </div>

              <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-2">{t.faqQ2}</h3>
                <p className="text-gray-700">
                  {t.faqA2}
                </p>
              </div>

              <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-2">{t.faqQ3}</h3>
                <p className="text-gray-700">
                  {t.faqA3}<a href="/settings/api" className="text-blue-600 hover:underline">{t.faqA3Link}</a>{t.faqA3After}
                </p>
              </div>
            </div>
          </section>

          <section className="bg-gray-50 rounded-lg p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">{t.summary}</h2>
            <ul className="space-y-2 text-gray-700">
              <li className="flex items-start">
                <span className="text-blue-600 mr-2">✓</span>
                <span>{t.summaryPoint1}</span>
              </li>
              <li className="flex items-start">
                <span className="text-blue-600 mr-2">✓</span>
                <span>{t.summaryPoint2}</span>
              </li>
              <li className="flex items-start">
                <span className="text-blue-600 mr-2">✓</span>
                <span>{t.summaryPoint3}</span>
              </li>
              <li className="flex items-start">
                <span className="text-blue-600 mr-2">✓</span>
                <span>{t.summaryPoint4}</span>
              </li>
            </ul>
          </section>

          <footer className="pt-6 border-t text-center">
            <Link href="/" className="text-blue-600 hover:underline">
              {t.backToTop}
            </Link>
          </footer>
        </article>
      </div>
    </div>
  );
}
