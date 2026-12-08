# -*- coding: utf-8 -*-
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "docs"

HEAD = """<!DOCTYPE html>
<html lang="bs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Poglavlje 2 — Chat, JSON Baza, API, Historija | AI u praksi</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/javascript.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/json.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/bash.min.js"></script>
  <link rel="stylesheet" href="style.css">
</head>
<body data-page="dan2" data-prev="dan1.html" data-next="dan3.html">
  <div class="progress-bar"></div>
  <button class="sidebar-toggle" aria-label="Otvori navigaciju">&#9776;</button>
  <div class="sidebar-overlay"></div>
  <div class="page-wrapper">
    <aside class="sidebar">
      <div class="sidebar-header">
        <a href="index.html" class="logo">AI u praksi</a>
        <div class="subtitle">LLMs &amp; AI Tools in IT</div>
      </div>
      <div class="sidebar-search">
        <input type="text" placeholder="Pretraži dokumentaciju..." aria-label="Pretraga">
      </div>
      <nav class="sidebar-nav" aria-label="Sadržaj stranice"></nav>
      <nav class="sidebar-pages" aria-label="Sve stranice"></nav>
    </aside>
    <div class="main-content">
      <header class="page-header">
        <nav class="breadcrumbs" aria-label="Breadcrumb"></nav>
      </header>
      <main class="content">
"""

FOOT = """
        <nav class="chapter-nav">
          <a href="dan1.html" class="prev">
            <span class="nav-label">&larr; Prethodno poglavlje</span>
            <span class="nav-title">Poglavlje 1 — Tokeni i Temperatura</span>
          </a>
          <a href="dan3.html" class="next">
            <span class="nav-label">Sljedeće poglavlje &rarr;</span>
            <span class="nav-title">Poglavlje 3 — Ollama</span>
          </a>
        </nav>
        <footer class="page-footer">
          <p>AI u praksi — Primjena LLM-ova i AI alata u IT-u · Pripremio: doc. dr. Erkan Islamović · Verzija dokumenta: 2.0</p>
        </footer>
      </main>
    </div>
  </div>
  <script src="nav.js"></script>
</body>
</html>
"""

body = (ROOT / "_dan2_body.html").read_text(encoding="utf-8")
(ROOT / "dan2.html").write_text(HEAD + body + FOOT, encoding="utf-8")
print("Wrote dan2.html,", len((HEAD + body + FOOT).splitlines()), "lines")
