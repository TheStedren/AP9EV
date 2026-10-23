# Úkol 2 – Genetický algoritmus - reálné parametry

## Zadání
Cílem úlohy je implementovat a experimentálně porovnat různé varianty genetického algoritmu (GA) určené pro řešení spojitých optimalizačních problémů s reálnými parametry. Testování probíhá na třech standardních benchmarkových funkcích (**Sphere**, **Schwefel**, **Rastrigin**) v dimenzi $D = 10$.

Porovnávané varianty kódování a operátorů:
1. **Binární překódování (32 bitů na dimenzi):**
   - **IEEE 754** (single precision float – znaménko, exponent, mantisa).
   - **Fixed-Point** (pevná řádová čárka – znaménko, celá a zlomková část).
   - **Binary Coded Decimal (BCD)** (8 dekadických číslic, 4 bity na číslici s lineárním škálováním).
2. **Reálný GA (Real-valued):**
   - Jednobodové křížení mezi dimenzemi + náhodná mutace s normálním rozložením ($x + \mathcal{N}(0, \sigma^2)$) s různou volbou $\sigma$ a pravděpodobnosti mutace.
   - Jednobodové křížení mezi dimenzemi + rovnoměrná náhodná mutace z celého definičního oboru.

Kritériem ukončení je **10 000 ohodnocení účelové funkce**, přičemž každý experiment je vyhodnocen statisticky z **10 nezávislých běhů**.


## Spuštění

```bash
python main.py
```

Program spustí 10 běhů pro všechny varianty na třech 10D testovacích funkcích, vygeneruje konvergenční grafy `sphere_graf.png`, `schwefel_graf.png` a `rastrigin_graf.png`, statistické výsledky uloží do souboru `statistiky_ga.csv` a tabulku vlivu σ a pravděpodobnosti mutace u Gaussovské mutace (nejlepší a nejhorší kombinace) do souboru `ladeni_gauss.csv`.

## Shrnutí výsledků

### Tabulkové výstupy

#### Srovnání všech variant
Tabulka níže uvádí statistiky po dosažení 10 000 vyhodnocení (minimální, maximální, průměrná hodnota, medián a směrodatná odchylka) napříč 10 běhy. Gaussovská mutace je zde spuštěna s nejlepší kombinací $\sigma$ a $p_m$ pro danou funkci. Kompletní data se generují do souboru `statistiky_ga.csv`.

| Problém | Algoritmus | Nejlepší | Nejhorší | Průměr | Medián | Směrodatná odchylka |
|:--|:--|--:|--:|--:|--:|--:|
| Sphere | Binary: IEEE 754 | 1.502e-80 | 4.033e-78 | 7.429e-79 | 1.949e-79 | 1.165e-78 |
| Sphere | Binary: Fixed-Point | 109.5 | 209.7 | 176.1 | 170.4 | 32.28 |
| Sphere | Binary: BCD | 4.876e-13 | 10.49 | 2.726 | 2.097 | 2.782 |
| Sphere | Real: Gauss Mut. | 1.212e-05 | 7.113e-05 | 4.406e-05 | 4.32e-05 | 1.638e-05 |
| Sphere | Real: Uniform Mut. | 0.008158 | 0.03269 | 0.01943 | 0.0176 | 0.008367 |
| Schwefel | Binary: IEEE 754 | 2147 | 2563 | 2358 | 2384 | 101.1 |
| Schwefel | Binary: Fixed-Point | 811 | 1575 | 1057 | 1014 | 205.7 |
| Schwefel | Binary: BCD | 0.4741 | 264.8 | 135.7 | 140.5 | 68.72 |
| Schwefel | Real: Gauss Mut. | 5.578 | 248.2 | 186.1 | 239.1 | 78.55 |
| Schwefel | Real: Uniform Mut. | 11.97 | 64.01 | 22.89 | 16.93 | 14.91 |
| Rastrigin | Binary: IEEE 754 | 0 | 0 | 0 | 0 | 0 |
| Rastrigin | Binary: Fixed-Point | 134.1 | 260.3 | 193.5 | 203.5 | 35.94 |
| Rastrigin | Binary: BCD | 2.944e-05 | 18.28 | 4.733 | 3.486 | 4.743 |
| Rastrigin | Real: Gauss Mut. | 0.08493 | 0.7663 | 0.3516 | 0.2968 | 0.2069 |
| Rastrigin | Real: Uniform Mut. | 0.7035 | 4.358 | 2.123 | 1.774 | 1.066 |

#### Vliv sigma a pravděpodobnosti mutace
Tabulka uvádí pro každou funkci nejlepší a nejhorší z testovaných kombinací $\sigma$ a $p_m$ u Gaussovské mutace (podle průměru z 10 běhů po 10 000 ohodnoceních). Testovala se mřížka $\sigma_{rel} \in \{0.01, 0.05, 0.1, 0.3\}$ × $p_m \in \{0.1, 0.3, 0.5, 1.0\}$, kde $\sigma = \sigma_{rel} \cdot (ub - lb)$.

| Problém | Nejlepší | Nejhorší |
|:--|:--|:--|
| Sphere | σ = 0.01, p_m = 0.1, průměr = 5.927e-05 | σ = 0.3, p_m = 1, průměr = 12.48 |
| Schwefel | σ = 0.3, p_m = 0.1, průměr = 132.7 | σ = 0.3, p_m = 1, průměr = 2010 |
| Rastrigin | σ = 0.1, p_m = 0.1, průměr = 0.3423 | σ = 0.3, p_m = 1, průměr = 77.71 |

### Obrázkové výstupy
Konvergenční křivky zobrazují vývoj nejlepší hodnoty účelové funkce v závislosti na počtu ohodnocení ($10\,000$ evaluací):

<img src="sphere_graf.png" alt="Konvergenční graf pro funkci Sphere" width="70%">

*Obrázek 1: Průměrný konvergenční graf pro funkci Sphere.*

<img src="schwefel_graf.png" alt="Konvergenční graf pro funkci Schwefel" width="70%">

*Obrázek 2: Průměrný konvergenční graf pro funkci Schwefel.*

<img src="rastrigin_graf.png" alt="Konvergenční graf pro funkci Rastrigin" width="70%">

*Obrázek 3: Průměrný konvergenční graf pro funkci Rastrigin.*


## Závěr
Z výsledků je vidět, že neexistuje univerzálně nejlepší varianta GA. Pořadí metod se mezi funkcemi výrazně mění a závisí hlavně na tom, kde leží optimum vzhledem ke kódování a jak členitá funkce je.

**Sphere.** Zdaleka nejlépe dopadl IEEE 754 (průměr 7.4·10⁻⁷⁹), protože čísla ve floatu jsou nejhustší kolem nuly, kde leží optimum. Z reálných variant je lepší Gaussova mutace (4.4·10⁻⁵), protože malé $\sigma$ umožňuje jemné dolaďování, kdežto uniformní mutace (1.9·10⁻²) jen náhodně skáče po celém oboru. BCD (2.73) je nespolehlivé: jeden běh dosáhl 4.9·10⁻¹³, jiný jen 10.5, protože optimum leží uprostřed oboru, kde se při malé změně hodnoty mění hodně bitů najednou (Hammingova bariéra). Fixed-Point je nejhorší (176), protože 10 bitů pro celou část je na obor ±5.12 zbytečně mnoho a většina genů se hned ořízne na hranici.

**Schwefel.** Pořadí je jiné: s velkým náskokem vede uniformní mutace (22.9), protože na Schwefelu jsou potřeba velké skoky a ta umí gen přehodit kamkoli v oboru. Gaussova mutace (186) má velký rozptyl: část běhů dosáhne hodnot v řádu jednotek až desítek (nejlepší 5.6), ale zhruba polovina uvázne s jedním až dvěma geny v lokálním optimu kolem x ≈ −302, proto je medián 239. BCD (136) zpočátku konverguje rychle, ale po zhruba 3000 ohodnoceních se zasekne. Fixed-Point (1057) a hlavně IEEE 754 (2358) jsou nejhorší, u IEEE se do okolí 421 trefí jen malý zlomek náhodných genů.

**Rastrigin.** IEEE 754 dosáhl ve všech bězích hodnoty 0 (přibližně po 400 ohodnoceních), ale opět jen díky tomu, že optimum leží v nule: geny se dostaly tak blízko nule, že je funkce od optima ve float64 nerozliší. Z ostatních metod je nejlepší Gaussova mutace (0.35), pak uniformní (2.12) a BCD (4.73), které po zhruba 3000 ohodnoceních stagnuje. Fixed-Point (194) selhává ze stejného důvodu jako u Sphere. Na rozdíl od Sphere zde nevychází nejlépe nejmenší $\sigma$, protože jsou potřeba i větší kroky k přeskoku mezi lokálními minimy.

**Shrnutí.** IEEE 754 vyhrává tam, kde leží optimum v nule (Sphere, Rastrigin), a na Schwefelu naopak propadá. Reálný GA je na všech třech funkcích mezi třemi nejlepšími: Gaussova mutace s dobře zvoleným $\sigma$ a $p_m$ je po IEEE 754 nejlepší na Sphere a Rastriginu, uniformní mutace je nejlepší a nejstabilnější na Schwefelu, kde Gaussova mutace uvízne v lokálních optimech. BCD je průměrné kvůli Hammingově bariéře a předčasnému zastavení pokroku a Fixed-Point je na Sphere a Rastriginu nejhorší, protože má příliš velkou celou část vzhledem k oboru.