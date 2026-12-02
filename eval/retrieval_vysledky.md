# Hodnotenie vyhľadávania (bez LLM)

2026-11-30 23:27 · top-k = 5

| embedding model | dokumentov | konfigurácia | otázok | hit@k | MRR | po otázkach |
|---|---|---|---|---|---|---|
| bge-m3 | 10 | iba vektor | 14 | 100% | 0.94 | ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ |
| bge-m3 | 10 | vektor + BM25 | 14 | 100% | 0.90 | ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ ✅ |
