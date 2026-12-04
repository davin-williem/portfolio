// ─────────────────────────────────────────────────────────────
//  Edit this file to personalise the portfolio.
//  Everything marked TODO is a placeholder.
// ─────────────────────────────────────────────────────────────

export const profile = {
  name: 'Your Name', // TODO
  role: 'Web Developer & AI Engineer', // TODO
  location: 'Remote', // TODO
  pitch:
    'I build fast, accessible websites for small businesses and practical AI tools that answer questions from your own documents.',
  about: [
    // TODO: rewrite in your own words
    'I work across the stack — from pixel-careful landing pages to Python backends with retrieval-augmented generation.',
    'I care about the boring details that make things trustworthy: accessibility, performance, and AI answers that cite their sources.',
  ],
  email: 'you@example.com', // TODO
  github: 'https://github.com/your-handle', // TODO
  linkedin: 'https://www.linkedin.com/in/your-handle', // TODO
};

export const skills = [
  { group: 'Frontend', items: ['HTML & CSS', 'Tailwind CSS', 'TypeScript', 'Astro', 'Accessibility', 'Responsive design'] },
  { group: 'Backend', items: ['Python', 'FastAPI', 'REST APIs', 'Serverless functions'] },
  { group: 'AI / LLM', items: ['RAG pipelines', 'LangChain', 'Embeddings & vector search', 'Prompt engineering', 'Groq / Ollama'] },
  { group: 'Delivery', items: ['Vercel', 'Git & GitHub', 'Lighthouse audits', 'SEO basics'] },
];

export type Project = {
  slug: string;
  title: string;
  kind: string;
  url: string; // live Vercel URL; '' shows "Deploying soon"
  shot: string;
  tags: string[];
  problem: string;
  approach: string;
  result: string;
  featured?: boolean;
};

export const projects: Project[] = [
  {
    slug: 'docchat',
    title: 'DocChat — PDF Q&A with citations',
    kind: 'AI demo',
    url: 'https://docchat-rag-demo.vercel.app',
    shot: '/shots/docchat.png',
    tags: ['Python', 'LangChain', 'Groq', 'BM25', 'RAG', 'Vercel Functions'],
    problem:
      'Patients ask a clinic the same questions all day, and the answers are buried in a PDF handbook. A generic chatbot would make things up.',
    approach:
      'Ported my local RAG app (FastAPI + ChromaDB + Ollama) to free serverless hosting. Embeddings pushed the function past Vercel\'s 225 MB limit, so retrieval became pure-Python BM25 over page-tagged chunks, with gpt-oss-120b on Groq via LangChain answering.',
    result:
      'The model cites snippets as [N] and code maps them to real page numbers, so citations cannot be hallucinated. Retrieval check: the right page is in the context for 11/12 test questions, including paraphrases.',
    featured: true,
  },
  {
    slug: 'clinic',
    title: 'Harbor Family Clinic',
    kind: 'Landing page',
    url: 'https://harbor-family-clinic.vercel.app',
    shot: '/shots/clinic.png',
    tags: ['Astro', 'Tailwind', 'Accessibility', 'Forms'],
    problem: 'A family practice needs a site that feels calm and trustworthy, and gets patients to book without calling.',
    approach:
      'Clear hierarchy, an emergency notice up top, a validated booking form, plain-language fees and insurance, and a link to the AI handbook assistant.',
    result: 'Fully responsive and keyboard-accessible, with no client framework — just ~1 KB of JavaScript for the form.',
  },
  {
    slug: 'cafe',
    title: 'Ember & Oat Café',
    kind: 'Landing page',
    url: 'https://ember-and-oat-cafe-swart.vercel.app',
    shot: '/shots/cafe.png',
    tags: ['Astro', 'Tailwind', 'Editorial design'],
    problem: 'A neighbourhood café wants a warm online presence that shows the menu and fills tables.',
    approach: 'Editorial typography, a tabbed menu, opening hours with a map, and a front-end reservation form.',
    result: 'A distinct brand look built from CSS and SVG only — no stock photos — so it loads fast on mobile data.',
  },
  {
    slug: 'saas',
    title: 'Flowboard',
    kind: 'Landing page',
    url: 'https://flowboard-saas-one.vercel.app',
    shot: '/shots/saas.png',
    tags: ['Astro', 'Tailwind', 'Conversion design'],
    problem: 'A B2B task and analytics product needs a page that explains value quickly and converts visitors into trials.',
    approach: 'Product mockup hero, feature grid, how-it-works steps, a monthly/yearly pricing toggle, testimonials and FAQ.',
    result: 'A modern SaaS page with interactive pricing and an accessible FAQ, using tiny amounts of vanilla JS.',
  },
];
