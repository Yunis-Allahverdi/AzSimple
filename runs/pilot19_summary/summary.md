# AzSimple Pilot 19 — Açıq Zero-Shot Modellər (Normallaşdırılmış)
*Tarix: 2026-12-10 00:18*

## 1. Ümumi Nəticələr (Overall)
| Model | N | SARI | Cümlə (söz) | Heca/söz | Uzun% | Sıxılma | Təmiz% | Rəqəm!% | Söz!% | Format!% | Kopya% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pilot19_baseline_identity` | 57 | 47.05 | 35.1 | 3.19 | 35.5% | 1.00 | 14.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| `pilot19_zeroshot_Llama-3.2-3B-Instruct` | 57 | 41.76 | 26.4 | 3.17 | 34.8% | 1.00 | 14.0% | 0.0% | 0.0% | 0.0% | 7.0% |
| `pilot19_zeroshot_Qwen2.5-1.5B-Instruct` | 57 | 38.67 | 13.3 | 2.87 | 29.4% | 2.06 | 12.3% | 0.0% | 0.0% | 63.2% | 0.0% |
| `pilot19_zeroshot_Qwen2.5-3B-Instruct` | 57 | 40.91 | 11.7 | 3.06 | 34.4% | 1.33 | 22.8% | 0.0% | 5.3% | 89.5% | 0.0% |
| `pilot19_zeroshot_gemma-2-2b-it` | 57 | 37.36 | 25.0 | 3.21 | 36.7% | 0.83 | 21.1% | 0.0% | 14.0% | 33.3% | 1.8% |

## 2. Domen Üzrə Nəticələr (Track 2 Tələbi)

### Domen: `bank`
| Model | N | SARI | Cümlə (söz) | Heca/söz | Uzun% | Sıxılma | Təmiz% | Rəqəm!% | Söz!% | Format!% | Kopya% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pilot19_baseline_identity` | 12 | 45.11 | 33.9 | 2.88 | 27.6% | 1.00 | 8.3% | 0.0% | 0.0% | 0.0% | 100.0% |
| `pilot19_zeroshot_Llama-3.2-3B-Instruct` | 12 | 39.13 | 25.3 | 2.90 | 27.5% | 0.97 | 8.3% | 0.0% | 0.0% | 0.0% | 8.3% |
| `pilot19_zeroshot_Qwen2.5-1.5B-Instruct` | 12 | 34.17 | 20.8 | 2.83 | 27.6% | 1.70 | 0.0% | 0.0% | 0.0% | 16.7% | 0.0% |
| `pilot19_zeroshot_Qwen2.5-3B-Instruct` | 12 | 37.73 | 14.5 | 2.92 | 30.1% | 1.09 | 8.3% | 0.0% | 16.7% | 75.0% | 0.0% |
| `pilot19_zeroshot_gemma-2-2b-it` | 12 | 35.72 | 20.7 | 2.94 | 31.0% | 0.78 | 8.3% | 0.0% | 33.3% | 16.7% | 0.0% |

### Domen: `qanun`
| Model | N | SARI | Cümlə (söz) | Heca/söz | Uzun% | Sıxılma | Təmiz% | Rəqəm!% | Söz!% | Format!% | Kopya% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pilot19_baseline_identity` | 45 | 47.57 | 35.4 | 3.28 | 37.6% | 1.00 | 15.6% | 0.0% | 0.0% | 0.0% | 100.0% |
| `pilot19_zeroshot_Llama-3.2-3B-Instruct` | 45 | 42.46 | 26.6 | 3.24 | 36.7% | 1.01 | 15.6% | 0.0% | 0.0% | 0.0% | 6.7% |
| `pilot19_zeroshot_Qwen2.5-1.5B-Instruct` | 45 | 39.87 | 11.3 | 2.88 | 29.8% | 2.15 | 15.6% | 0.0% | 0.0% | 75.6% | 0.0% |
| `pilot19_zeroshot_Qwen2.5-3B-Instruct` | 45 | 41.76 | 11.0 | 3.10 | 35.5% | 1.39 | 26.7% | 0.0% | 2.2% | 93.3% | 0.0% |
| `pilot19_zeroshot_gemma-2-2b-it` | 45 | 37.80 | 26.1 | 3.28 | 38.2% | 0.84 | 24.4% | 0.0% | 8.9% | 37.8% | 2.2% |

## 3. Səviyyə Üzrə Nəticələr (Track 2 Tələbi)

### Səviyyə: `usaq`
| Model | N | SARI | Cümlə (söz) | Heca/söz | Uzun% | Sıxılma | Təmiz% | Rəqəm!% | Söz!% | Format!% | Kopya% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pilot19_baseline_identity` | 19 | 41.41 | 35.1 | 3.19 | 35.5% | 1.00 | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| `pilot19_zeroshot_Llama-3.2-3B-Instruct` | 19 | 38.94 | 29.8 | 3.17 | 34.9% | 0.98 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| `pilot19_zeroshot_Qwen2.5-1.5B-Instruct` | 19 | 39.02 | 14.8 | 2.85 | 28.3% | 2.04 | 0.0% | 0.0% | 0.0% | 68.4% | 0.0% |
| `pilot19_zeroshot_Qwen2.5-3B-Instruct` | 19 | 38.49 | 11.2 | 3.11 | 35.9% | 1.05 | 5.3% | 0.0% | 0.0% | 84.2% | 0.0% |
| `pilot19_zeroshot_gemma-2-2b-it` | 19 | 37.08 | 25.1 | 3.18 | 35.6% | 0.72 | 10.5% | 0.0% | 15.8% | 0.0% | 5.3% |

### Səviyyə: `yeniyetme`
| Model | N | SARI | Cümlə (söz) | Heca/söz | Uzun% | Sıxılma | Təmiz% | Rəqəm!% | Söz!% | Format!% | Kopya% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pilot19_baseline_identity` | 19 | 47.26 | 35.1 | 3.19 | 35.5% | 1.00 | 10.5% | 0.0% | 0.0% | 0.0% | 100.0% |
| `pilot19_zeroshot_Llama-3.2-3B-Instruct` | 19 | 41.23 | 22.7 | 3.17 | 34.0% | 1.00 | 10.5% | 0.0% | 0.0% | 0.0% | 10.5% |
| `pilot19_zeroshot_Qwen2.5-1.5B-Instruct` | 19 | 39.30 | 14.1 | 2.97 | 32.4% | 2.19 | 10.5% | 0.0% | 0.0% | 73.7% | 0.0% |
| `pilot19_zeroshot_Qwen2.5-3B-Instruct` | 19 | 42.23 | 12.9 | 2.92 | 30.9% | 1.66 | 15.8% | 0.0% | 10.5% | 89.5% | 0.0% |
| `pilot19_zeroshot_gemma-2-2b-it` | 19 | 40.36 | 21.3 | 3.20 | 36.7% | 0.89 | 15.8% | 0.0% | 10.5% | 68.4% | 0.0% |

### Səviyyə: `umumi`
| Model | N | SARI | Cümlə (söz) | Heca/söz | Uzun% | Sıxılma | Təmiz% | Rəqəm!% | Söz!% | Format!% | Kopya% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pilot19_baseline_identity` | 19 | 52.48 | 35.1 | 3.19 | 35.5% | 1.00 | 31.6% | 0.0% | 0.0% | 0.0% | 100.0% |
| `pilot19_zeroshot_Llama-3.2-3B-Instruct` | 19 | 45.10 | 26.5 | 3.17 | 35.4% | 1.01 | 31.6% | 0.0% | 0.0% | 0.0% | 10.5% |
| `pilot19_zeroshot_Qwen2.5-1.5B-Instruct` | 19 | 37.69 | 11.0 | 2.80 | 27.4% | 1.94 | 26.3% | 0.0% | 0.0% | 47.4% | 0.0% |
| `pilot19_zeroshot_Qwen2.5-3B-Instruct` | 19 | 42.01 | 11.1 | 3.15 | 36.2% | 1.27 | 47.4% | 0.0% | 5.3% | 94.7% | 0.0% |
| `pilot19_zeroshot_gemma-2-2b-it` | 19 | 34.64 | 28.6 | 3.25 | 37.7% | 0.88 | 36.8% | 0.0% | 15.8% | 31.6% | 0.0% |
