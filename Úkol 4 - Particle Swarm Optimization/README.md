# Úkol 4 – Particle Swarm Optimization (PSO)

## Zadání
Cílem úlohy je implementovat tři varianty algoritmu PSO a otestovat jejich funkčnost na vybraných testovacích funkcích (**Sphere**, **Schwefel**, **Rastrigin**) v dimenzi $D = 10$:
1. **lineárně klesající setrvačnost** ($w = 0.8 \rightarrow 0.3$), $c_1 = c_2 = 2$, globální topologie (hvězda),
2. **konstantní setrvačnost** $w = 0.7$, $c_1 = c_2 = 1.49618$, globální topologie (hvězda),
3. **konstantní setrvačnost** $w = 0.7$, $c_1 = c_2 = 1.49618$, kruhová topologie (velikost sousedství 3).

## Spuštění

```bash
python main.py
```

Program spustí 30 běhů všech tří variant na třech 10D testovacích funkcích a do složky `results/` vygeneruje konvergenční grafy `sphere_graf.png`, `schwefel_graf.png` a `rastrigin_graf.png`, statistické výsledky `statistiky_pso.csv`, diagnostiku chování mimo oblast `diagnostika_pso.csv` a tabulku vlivu velikosti populace `ladeni_np.csv`.

## Shrnutí výsledků

### Tabulkové výstupy

#### Srovnání tří variant PSO
Tabulka uvádí statistiky po vyčerpání 10 000 ohodnocení (minimální, maximální, průměrná hodnota, medián a směrodatná odchylka) napříč 30 běhy, $NP = 30$. Setrvačnost u první varianty klesá lineárně podle spotřebovaných ohodnocení a kruhové okolí $N = 3$ znamená 3 sousedy vlevo a 3 vpravo podle ID jedince. Kompletní data se generují do souboru `statistiky_pso.csv`.

| Problém | Algoritmus | Nejlepší | Nejhorší | Průměr | Medián | Sm. odchylka |
|---|---|---:|---:|---:|---:|---:|
| Sphere | PSO: w 0.8→0.3, c=2, hvězda | 9.374e-17 | 7.932e-13 | 4.115e-14 | 4.894e-15 | 1.449e-13 |
| Sphere | PSO: w=0.7, c=1.496, hvězda | 1.132e-20 | 4.925e-18 | 4.026e-19 | 1.139e-19 | 9.163e-19 |
| Sphere | PSO: w=0.7, c=1.496, kruh (N=3) | 1.86e-16 | 4.339e-14 | 6.978e-15 | 3.219e-15 | 9.751e-15 |
| Schwefel | PSO: w 0.8→0.3, c=2, hvězda | 355.3 | 1244 | 858.7 | 917.9 | 250.8 |
| Schwefel | PSO: w=0.7, c=1.496, hvězda | 730.4 | 1796 | 1294 | 1352 | 294.4 |
| Schwefel | PSO: w=0.7, c=1.496, kruh (N=3) | 236.9 | 1546 | 1102 | 1184 | 293.5 |
| Rastrigin | PSO: w 0.8→0.3, c=2, hvězda | 0.995 | 10.64 | 5.501 | 4.975 | 2.039 |
| Rastrigin | PSO: w=0.7, c=1.496, hvězda | 1.99 | 19.9 | 9.257 | 8.461 | 4.402 |
| Rastrigin | PSO: w=0.7, c=1.496, kruh (N=3) | 3.98 | 11.94 | 7.067 | 6.965 | 2.281 |

#### Chování mimo prohledávanou oblast
Jedinec může prohledávanou oblast opustit, mimo ni se ale neohodnocuje (nespotřebuje ohodnocení a nemění svůj pBest) a do oblasti se může vrátit. Tabulka uvádí průměrný počet iterací a podíl pozic, které po aktualizaci skončily mimo oblast, ve tvaru *iterace / podíl*. Bez opuštění oblasti by každý běh měl $\lceil (10\,000 - 30)/30 \rceil = 333$ iterací; každá iterace navíc značí, že v některých iteracích část roje neohodnocovala.

| Problém | PSO: w 0.8→0.3, c=2, hvězda | PSO: w=0.7, c=1.496, hvězda | PSO: w=0.7, c=1.496, kruh (N=3) |
|---|---:|---:|---:|
| Sphere | 333 / 0.0 % | 333 / 0.0 % | 333 / 0.0 % |
| Schwefel | 356 / 6.5 % | 338 / 1.5 % | 344 / 3.2 % |
| Rastrigin | 333 / 0.0 % | 333 / 0.0 % | 333 / 0.1 % |

#### Vliv velikosti populace NP
Průměr (medián v závorce) nejlepší hodnoty z 30 běhů po 10 000 ohodnoceních pro $NP \in \{20, 30, 50, 100\}$. Hodnota $NP = 30$ byla zvolena předem a je stejná pro všechny tři varianty; tabulka ukazuje, jak moc na ní výsledky závisí.

| Problém | Algoritmus | NP = 20 | NP = 30 | NP = 50 | NP = 100 |
|---|---|---:|---:|---:|---:|
| Sphere | PSO: w 0.8→0.3, c=2, hvězda | 8.538e-19 (3.07e-20) | 4.115e-14 (4.894e-15) | 4.173e-10 (1.897e-10) | 3.524e-06 (1.887e-06) |
| Sphere | PSO: w=0.7, c=1.496, hvězda | 7.829e-27 (1.366e-27) | 4.026e-19 (1.139e-19) | 8.17e-13 (4.603e-13) | 2.42e-07 (1.827e-07) |
| Sphere | PSO: w=0.7, c=1.496, kruh (N=3) | 6.415e-22 (1.378e-22) | 6.978e-15 (3.219e-15) | 3.661e-09 (2.941e-09) | 5.763e-05 (5.456e-05) |
| Schwefel | PSO: w 0.8→0.3, c=2, hvězda | 950.1 (1017) | 858.7 (917.9) | 867.2 (917.9) | 920.8 (898.4) |
| Schwefel | PSO: w=0.7, c=1.496, hvězda | 1382 (1421) | 1294 (1352) | 1146 (1204) | 892.9 (898.2) |
| Schwefel | PSO: w=0.7, c=1.496, kruh (N=3) | 1260 (1333) | 1102 (1184) | 937.6 (918) | 988 (979.3) |
| Rastrigin | PSO: w 0.8→0.3, c=2, hvězda | 6.335 (5.97) | 5.501 (4.975) | 6.43 (6.052) | 7.38 (7.239) |
| Rastrigin | PSO: w=0.7, c=1.496, hvězda | 10.48 (9.95) | 9.257 (8.461) | 8.427 (7.96) | 6.852 (6.226) |
| Rastrigin | PSO: w=0.7, c=1.496, kruh (N=3) | 7.495 (6.965) | 7.067 (6.965) | 5.749 (5.067) | 6.942 (6.29) |


### Obrázkové výstupy
Konvergenční křivky zobrazují vývoj nejlepší hodnoty účelové funkce v závislosti na počtu ohodnocení ($10\,000$ evaluací). Každá křivka je průměr z 30 běhů. Osa y je logaritmická.

<img src="results/sphere_graf.png" alt="Konvergenční graf pro funkci Sphere" width="70%">

*Obrázek 1: Průměrný konvergenční graf pro funkci Sphere.*

<img src="results/schwefel_graf.png" alt="Konvergenční graf pro funkci Schwefel" width="70%">

*Obrázek 2: Průměrný konvergenční graf pro funkci Schwefel.*

<img src="results/rastrigin_graf.png" alt="Konvergenční graf pro funkci Rastrigin" width="70%">

*Obrázek 3: Průměrný konvergenční graf pro funkci Rastrigin.*


## Závěr
Z výsledků je vidět, že žádná z variant PSO není nejlepší na všech funkcích. Pořadí se mezi funkcemi mění a závisí hlavně na tom, zda funkce odměňuje rychlou konvergenci (Sphere), nebo udržení diverzity roje (Schwefel, Rastrigin).

**Sphere.** Na funkci Sphere je zdaleka nejlepší varianta s konstantní setrvačností a globální topologií. Její průměr je 4.0·10⁻¹⁹. Kruh dosáhl průměru 7.0·10⁻¹⁵ a lineárně klesající $w$ 4.1·10⁻¹⁴. Mediány těchto dvou variant jsou blízké (3.2·10⁻¹⁵ a 4.9·10⁻¹⁵). Průměr lineárně klesajícího $w$ je výrazně vyšší než jeho medián, protože nejhorší běh dosáhl až 7.9·10⁻¹³. Sphere je unimodální funkce, proto rychlé šíření informace o gBestu celým rojem pomáhá. Kruh tuto informaci naopak zpomaluje. Lineárně klesající $w$ je pravděpodobně pomalé kvůli velké setrvačnosti a $c_1 = c_2 = 2$ v první části rozpočtu. Jeho křivka je na konci stále nejstrmější, takže by s dalšími ohodnoceními část ztráty dohnalo.

**Schwefel.** Na Schwefelově funkci žádná varianta nenašla globální optimum. Nejlepší jednotlivý běh má hodnotu 237. Nejlépe dopadlo lineárně klesající $w$ (průměr 859, medián 918). Za ním následuje kruh (průměr 1102, medián 1184) a hvězda s konstantním $w$ (průměr 1294, medián 1352). Nejvýraznější je odstup lineárně klesajícího $w$ od hvězdy. Průměr kruhu leží mezi nimi. Směrodatné odchylky jsou 251 až 294, proto pořadí kruhu vůči oběma ostatním variantám není jisté. Podle grafu hvězda stagnuje už po cca 2 500 ohodnoceních. Kruh se zlepšuje o něco déle. Lineárně klesající $w$ se zlepšuje až do cca 6 000 ohodnocení. To odpovídá povaze funkce: optimum leží blízko hranice oboru ($x \approx 421$) a daleko od ostatních dobrých lokálních minim. Roj proto snadno uvízne jinde a dlouhý průzkum se vyplatí. Lineárně klesající $w$ nejčastěji opouští oblast (6.5 % pozic, u hvězdy 1.5 % a u kruhu 3.2 %). Jeho velké kroky pravděpodobně přestřelují k hranici, kde optimum leží. Pravidlo o neohodnocování mimo oblast se tedy uplatňuje právě zde. Kruh dosáhl nejlepšího jednotlivého běhu (237), ale i velmi špatných (nejhorší 1546). Lineárně klesající $w$ je vyrovnanější (355 až 1244).

**Rastrigin.** Na Rastriginově funkci má nejlepší průměr lineárně klesající $w$ (5.5, medián 5.0). Následuje kruh (7.1, medián 7.0) a hvězda s konstantním $w$ (9.3, medián 8.5). Hvězda má největší rozptyl (směrodatná odchylka 4.4, nejhorší běh 19.9). Podle grafu stagnuje po cca 4 000 ohodnoceních. Lineárně klesající $w$ je v první polovině rozpočtu nejpomalejší. Kolem 5 000 ohodnocení se ale dostane před obě ostatní varianty a klesá až do konce. Nejvýraznější je odstup lineárně klesajícího $w$ od hvězdy (5.5 vs. 9.3). Průměr kruhu leží mezi nimi. Směrodatné odchylky jsou 2.0 až 4.4, proto pořadí kruhu vůči oběma ostatním variantám není jisté. Kruh má přitom podstatně menší rozptyl než hvězda (směrodatná odchylka 2.3 oproti 4.4, nejhorší běh 11.9 oproti 19.9). Důvodem je pravděpodobně to, že pomalejší šíření informace snižuje riziko předčasného uvíznutí.

**Vliv populace.** Při pevném MAXFES znamená menší populace více iterací. Na Sphere je proto u všech variant lepší menší $NP$. Pro $NP = 20$ vychází průměry od 7.8·10⁻²⁷ do 8.5·10⁻¹⁹, pro $NP = 100$ jen 2.4·10⁻⁷ až 5.8·10⁻⁵. Hvězda s konstantním $w$ je nejlepší pro všechna $NP$. U variant s konstantním $w$ je to na multimodálních funkcích naopak a větší populace pomáhá. Na Schwefelu se hvězda zlepšila z 1294 pro $NP = 30$ na 893 pro $NP = 100$. Na Rastriginu se zlepšila z 10.5 pro $NP = 20$ na 6.9 pro $NP = 100$. Důvodem je pravděpodobně větší diverzita. Lineárně klesající $w$ je na Schwefelu na $NP$ téměř necitlivé (859–950). Na Rastriginu je nejlepší pro $NP = 30$ (5.5) a s dalším růstem se zhoršuje (7.4 pro $NP = 100$). Výhoda lineárně klesajícího $w$ na multimodálních funkcích proto platí hlavně pro malé populace. Pro $NP = 100$ je na Rastriginu nejhorší ze tří variant. Na Schwefelu je pro $NP = 100$ před ním hvězda (893 vs. 921). Zvolená hodnota $NP = 30$ je pro lineárně klesající $w$ nejlepší na Schwefelu i Rastriginu. Pro konstantní varianty by na multimodálních funkcích bylo lepší $NP$ 50–100 a pro Sphere $NP = 20$.

**Shrnutí.** Konstantní $w = 0.7$ s $c_1 = c_2 = 1.49618$ a globální topologií je nejlepší na unimodální Sphere. Na multimodálních funkcích při $NP = 30$ ale předčasně stagnuje. Lineárně klesající $w$ s $c_1 = c_2 = 2$ je pomalejší, ale díky delšímu průzkumu nejlepší na Schwefelu a Rastriginu. S rostoucím $NP$ se tato výhoda ztrácí. Kruhová topologie se při stejných parametrech od hvězdy na multimodálních funkcích zlepšila (Schwefel 1102 vs. 1294, Rastrigin 7.1 vs. 9.3). Při směrodatných odchylkách běhů (Schwefel 294, Rastrigin 2.3 a 4.4) to ale nelze brát jako jisté. Na Sphere kruh dopadl výrazně hůř (7.0·10⁻¹⁵ vs. 4.0·10⁻¹⁹). Výsledky pocházejí z 30 běhů s jednou sadou náhodných čísel, proto je třeba menší rozdíly mezi variantami brát s rezervou. Žádná varianta nenašla optimum Schwefelovy funkce. K tomu by bylo potřeba buď víc ohodnocení, nebo výrazně silnější mechanismus udržení diverzity roje.
