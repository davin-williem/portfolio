// All text, numbers and links on the site live here.
// Every number comes from the CV or from the linked project's own repo.

export const profile = {
  name: 'Davin Williem',
  role: 'AI/ML Developer',
  headline: 'I build AI systems that take in something messy and return something useful.',
  intro:
    'AI/ML developer and Informatics Engineering graduate in Indonesia. I have built LLM agents, OCR, computer vision and forecasting tools, during an internship at PT Sat Nusapersada and in my other projects.',
  description:
    'Davin Williem is an AI/ML developer working on LLM agents, OCR, computer vision and forecasting.',
  email: 'davinwilliem7@gmail.com',
  github: 'https://github.com/davin-williem',
  linkedin: 'https://www.linkedin.com/in/davin-williem',
  // Put a CV without a phone number in public/ and set this to '/file-name.pdf'
  // to show the download link.
  cvUrl: '/davin-williem-cv.pdf' as string | null,
};

export type Flow = {
  steps: string[];
  /** Draws a return path under two steps (zero-based indexes). */
  loop?: { from: number; to: number; label: string };
};

export type Chart =
  | { kind: 'bars'; title: string; max: number; unit: string; digits?: number; bars: { label: string; value: number }[] }
  | { kind: 'range'; title: string; low: number; high: number; label: string };

export type Entry = {
  id: string;
  title: string;
  date?: string;
  /** Shown in the list at the top of the page. */
  input: string;
  output: string;
  summary: string;
  points: string[];
  tools: string[];
  flow?: Flow;
  chart?: Chart;
  repo?: string;
};

export const internship = {
  company: 'PT Sat Nusapersada Tbk',
  role: 'AI/ML Developer Intern',
  place: 'Batam, Indonesia',
  date: 'Sep 2025 to May 2026',
  note: 'Diagrams are simplified and contain no company data.',
};

export const work: Entry[] = [
  {
    id: 'text-to-sql',
    title: 'Text-to-SQL data assistant',
    input: 'A business question',
    output: 'An answer from the database',
    summary:
      'An enterprise chatbot that turns questions into SQL, built on a modular multi-agent architecture by a team of three engineers.',
    points: [
      'Wrote the orchestrator and business-scope system prompts, which enforced business rules and measurably reduced hallucinations.',
      'Benchmarked Qwen, MiniMax, Gemma and DeepSeek on accuracy, analytical depth and latency to guide model selection.',
      'Diagnosed critical failures, including lost context in follow-up questions and wrong division-level totals. The findings fed directly into a self-healing SQL pipeline.',
    ],
    tools: ['LangChain', 'LLMs', 'prompt engineering', 'SQL'],
    flow: {
      steps: ['Question', 'Orchestrator', 'SQL query', 'Answer'],
      loop: { from: 2, to: 1, label: 'Self-healing' },
    },
  },
  {
    id: 'document-extractor',
    title: 'Automated document extractor',
    input: 'A scanned PDF',
    output: 'Its 6-digit document ID',
    summary:
      'A standalone Windows program that finds document IDs in both text-based and scanned PDFs, replacing manual lookup.',
    points: [
      'Combined PaddleOCR (PP-OCRv5) with custom regex filters.',
      'Deployed it into an RPA workflow, fully automating a back-office document task.',
    ],
    tools: ['Python', 'PaddleOCR', 'regex', 'PyInstaller'],
    flow: { steps: ['PDF', 'OCR', 'Regex filter', 'Document ID'] },
  },
  {
    id: 'face-recognition',
    title: 'Face recognition on live video',
    input: 'Live video',
    output: 'Who is in the frame',
    summary: 'An end-to-end pipeline that detects faces, tracks them in real time and recognizes who they are.',
    points: [
      'Compared face embeddings with cosine similarity to keep identification accurate under changing light.',
    ],
    tools: ['Python', 'OpenCV', 'face embeddings'],
    flow: { steps: ['Detect', 'Track', 'Embed and compare', 'Identity'] },
  },
];

export const projects: Entry[] = [
  {
    id: 'air-quality',
    title: 'IoT air quality prediction',
    date: 'Final year project, 2025',
    input: 'Air sensor readings',
    output: 'Pollution levels 24 hours ahead',
    summary:
      'A complete IoT system that monitors air quality in real time and forecasts PM2.5, PM10 and NO2 a day ahead.',
    points: [
      'Trained random forest regression on 3,341 rows of Jakarta air quality data, using lag, moving-average and calendar features.',
      'Tested on the most recent 20% of the data, held back from training. Mean absolute error was 1.84 to 3.85.',
      'Built a React dashboard and Telegram alerts for unsafe pollutant levels.',
    ],
    tools: ['random forest', 'ESP32', 'MQTT', 'MongoDB', 'React'],
    chart: { kind: 'range', title: 'Test R² (1 is a perfect fit)', low: 0.92, high: 0.95, label: '0.92 to 0.95' },
  },
  {
    id: 'summarization',
    title: 'Health article summarization',
    date: 'Team project, Apr to Jul 2025',
    input: 'A biomedical article',
    output: 'A short summary',
    summary:
      'A PEGASUS-PubMed transformer fine-tuned to write abstractive summaries of biomedical articles. I developed the model and integrated it into the web app.',
    points: [
      'Fine-tuned with the Hugging Face Seq2SeqTrainer.',
      'Integrated the fine-tuned model into a Flask web app that summarizes articles in real time.',
    ],
    tools: ['Hugging Face', 'PEGASUS', 'transfer learning', 'Flask'],
    chart: {
      kind: 'bars',
      title: 'ROUGE score, overlap with human-written abstracts',
      max: 100,
      unit: '%',
      bars: [
        { label: 'ROUGE-1', value: 45.5 },
        { label: 'ROUGE-2', value: 19.8 },
        { label: 'ROUGE-L', value: 28.7 },
      ],
    },
    repo: 'https://github.com/davin-williem/NLP',
  },
  {
    id: 'unemployment',
    title: 'Unemployment rate forecasting',
    date: 'Team project, May to Jul 2025',
    input: 'A year of unemployment rates',
    output: 'Next month, for 7 age groups',
    summary:
      'An LSTM model that learns from 16 years of monthly data to forecast unemployment for seven age groups at once.',
    points: [
      'Each forecast uses the previous 12 months. Feeding predictions back in extends it a full year ahead.',
      'Tested on the most recent 20% of the data, held back from training.',
      'Errors were lowest for ages 55 to 64 and highest for ages 16 to 19.',
    ],
    tools: ['TensorFlow', 'LSTM', 'scikit-learn', 'pandas'],
    chart: {
      kind: 'bars',
      title: 'Mean absolute error by age group, in percentage points (lower is better)',
      max: 5,
      unit: '',
      digits: 2,
      bars: [
        { label: '16 to 19', value: 4.32 },
        { label: '20 to 24', value: 0.89 },
        { label: '25 to 34', value: 0.5 },
        { label: '35 to 44', value: 0.43 },
        { label: '45 to 54', value: 0.63 },
        { label: '55 to 64', value: 0.35 },
        { label: '65 and over', value: 0.52 },
      ],
    },
    repo: 'https://github.com/davin-williem/time_series',
  },
  {
    id: 'kalfit',
    title: 'KalFit calorie estimator',
    date: 'Oct 2024 to Jan 2025',
    input: 'Protein, fat and carbs',
    output: 'Estimated calories',
    summary: 'An Android health app that estimates the calories in food from its nutritional values, on the phone itself.',
    points: [
      'Trained a linear regression model and converted it to TensorFlow Lite for on-device inference.',
      'Built the app in Kotlin with an MVVM architecture.',
    ],
    tools: ['Kotlin', 'TensorFlow Lite', 'linear regression'],
    chart: { kind: 'range', title: 'R² (1 is a perfect fit)', low: 0.92, high: 0.92, label: 'About 0.92' },
    repo: 'https://github.com/davin-williem/KalFit',
  },
  {
    id: 'age-classification',
    title: 'Facial age classification',
    date: 'Mar to May 2025',
    input: 'A photo of a face',
    output: 'One of 6 age groups',
    summary: 'A web app that finds the face in an uploaded photo and classifies its age group.',
    points: [
      'Trained a CNN, with MTCNN detecting and cropping the face first.',
      'Added upload validation and a 16 MB size cap to prevent server overload.',
    ],
    tools: ['TensorFlow', 'CNN', 'MTCNN', 'Flask'],
    flow: { steps: ['Photo', 'Face crop', 'CNN', 'Age group'] },
  },
];

export const alsoBuilt = [
  'A star-schema data warehouse and Tableau forecasting dashboard for COVID-19 case trends in Indonesia.',
  'A Laravel and MySQL inventory system with point of sale and printable reports, for a retail client.',
];

export const education = {
  school: 'Politeknik Caltex Riau',
  degree: 'Applied Bachelor of Informatics Engineering',
  detail: 'GPA 3.79',
  date: 'Sep 2022 to Oct 2026',
};

export const activities = [
  {
    title: 'CSIRT training and development core member',
    detail:
      'Led cybersecurity training every two weeks for 20 to 30 participants, covering ethical hacking, digital forensics and security awareness.',
    date: '2023 to 2024',
  },
  {
    title: 'CSIRT Seminar and CSIRT Goes To School',
    detail: 'Organizing committee for cybersecurity outreach to high-school and university students.',
    date: '2024',
  },
  { title: 'Capture-the-flag competitions', detail: 'LINE CTF, International C-PROM and Wreckit CTF.', date: '2023' },
  { title: 'Japanese, JLPT N3', detail: 'Passed the Japanese Language Proficiency Test at level N3.', date: 'Jul 2026' },
];

export const skills = [
  { group: 'Languages', items: 'Python, Kotlin, SQL, PHP, JavaScript' },
  {
    group: 'LLMs and NLP',
    items: 'LangChain, multi-agent systems, prompt engineering, Text-to-SQL, model benchmarking, Hugging Face Transformers, transfer learning',
  },
  { group: 'Forecasting and ML', items: 'Time-series forecasting, LSTM, random forest, linear regression' },
  { group: 'Vision and OCR', items: 'OpenCV, PaddleOCR (PP-OCRv5), MTCNN, CNNs, face recognition with embeddings' },
  { group: 'IoT and web', items: 'ESP32, MQTT, SDS011, MQ-135 and DHT22 sensors, React, Telegram alerts' },
  { group: 'Frameworks and tools', items: 'Flask, TensorFlow, TensorFlow Lite, Laravel, PyInstaller' },
  { group: 'Data', items: 'MySQL, MongoDB, star-schema warehousing, Tableau' },
];
