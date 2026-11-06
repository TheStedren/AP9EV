# Úkol 3 – Diferenciální evoluce

## Zadání
Cílem úlohy je implementovat diferenciální evoluci (DE) ve třech variantách a experimentálně je porovnat na třech standardních benchmarkových funkcích (**Sphere**, **Schwefel**, **Rastrigin**) v dimenzi $D = 10$:
1. **DE/rand/1/bin** – $v_i = x_{r1} + F \cdot (x_{r2} - x_{r3})$
2. **DE/best/1/bin** – $v_i = x_{best} + F \cdot (x_{r1} - x_{r2})$
3. **jDE** – adaptivní varianta (mutace rand/1) se samoadaptací parametrů $F$ a $CR$ každého jedince.

Kritériem ukončení je **10 000 ohodnocení účelové funkce**, každý experiment je vyhodnocen statisticky z **10 nezávislých běhů**. Součástí protokolu je ukázka funkčnosti – konvergenční grafy.

## Spuštění

```bash
python main.py
```

Program spustí 10 běhů pro všechny tři varianty na třech 10D testovacích funkcích a do složky `results/` vygeneruje konvergenční grafy `sphere_graf.png`, `schwefel_graf.png` a `rastrigin_graf.png`, graf vývoje parametrů jDE `jde_parametry.png`, statistické výsledky uloží do `statistiky_de.csv` a tabulky vlivu velikosti populace a prahu křížení do `ladeni_np.csv` a `ladeni_cr.csv`.


## Shrnutí výsledků

### Tabulkové výstupy

#### Srovnání tří variant DE
Tabulka uvádí statistiky po dosažení 10 000 vyhodnocení (minimální, maximální, průměrná hodnota, medián a směrodatná odchylka) napříč 10 běhy. Kompletní data se generují do souboru `statistiky_de.csv`.

| Problém | Algoritmus | Nejlepší | Nejhorší | Průměr | Medián | Sm. odchylka |
|---|---|---:|---:|---:|---:|---:|
| Sphere | DE/rand/1/bin | 3.505e-16 | 6.911e-14 | 1.583e-14 | 9.488e-15 | 1.976e-14 |
| Sphere | DE/best/1/bin | 8.323e-11 | 0.05861 | 0.01163 | 0.001763 | 0.01957 |
| Sphere | jDE | 4.098e-18 | 2.108e-15 | 7.09e-16 | 4.225e-16 | 6.852e-16 |
| Schwefel | DE/rand/1/bin | 0.1757 | 981.5 | 354.8 | 128.9 | 419.8 |
| Schwefel | DE/best/1/bin | 355.4 | 1441 | 897.8 | 847.7 | 353.5 |
| Schwefel | jDE | 0.0001273 | 0.0001288 | 0.0001275 | 0.0001273 | 4.887e-07 |
| Rastrigin | DE/rand/1/bin | 13.26 | 24.57 | 22.02 | 23.27 | 3.382 |
| Rastrigin | DE/best/1/bin | 6.972 | 25.9 | 14.04 | 13.93 | 5.624 |
| Rastrigin | jDE | 2.169e-06 | 0.1708 | 0.01781 | 0.0002139 | 0.05378 |


#### Vliv velikosti populace NP
Průměrná nejlepší hodnota z 10 běhů po 10 000 ohodnoceních. Hodnota $NP = 30$ ($3 \cdot D$) byla zvolena předem a je stejná pro všechny tři varianty; tabulka ukazuje, jak moc na ní výsledky závisí.

| Problém | Algoritmus | NP = 10 | NP = 20 | NP = 30 | NP = 50 | NP = 100 |
|---|---|---:|---:|---:|---:|---:|
| Sphere | DE/rand/1/bin | 0.05524 | 1.468e-14 | 1.583e-14 | 4.653e-08 | 0.00132 |
| Sphere | DE/best/1/bin | 3.346 | 0.07547 | 0.01163 | 4.078e-05 | 2.428e-18 |
| Sphere | jDE | 0.2708 | 1.755e-22 | 7.09e-16 | 1.616e-09 | 0.0004859 |
| Schwefel | DE/rand/1/bin | 423.4 | 35.53 | 354.8 | 1160 | 1441 |
| Schwefel | DE/best/1/bin | 1515 | 901.2 | 897.8 | 580.4 | 361.2 |
| Schwefel | jDE | 229 | 106.6 | 0.0001275 | 0.4224 | 444.7 |
| Rastrigin | DE/rand/1/bin | 7.563 | 12.04 | 22.02 | 28.7 | 32.95 |
| Rastrigin | DE/best/1/bin | 28.68 | 16.35 | 14.04 | 10.85 | 7.75 |
| Rastrigin | jDE | 2.357 | 0.0995 | 0.01781 | 3.964 | 11.96 |


#### Vliv prahu křížení CR
Pro Rand/1 a Best/1 byl navíc otestován práh křížení $CR \in \{0.2, 0.5, 0.8\}$ ($F = 0.5$, $NP = 30$). Tabulka uvádí průměr z 10 běhů (medián v závorce). Hodnota $CR = 0.8$ odpovídá hlavní tabulce. jDE $CR$ ladit nepotřebuje, proto v tabulce není.

| Problém | Algoritmus | CR = 0.2 | CR = 0.5 | CR = 0.8 |
|---|---|---:|---:|---:|
| Sphere | DE/rand/1/bin | 9.455e-14 (8.577e-14) | 8.64e-15 (4.111e-15) | 1.583e-14 (9.488e-15) |
| Sphere | DE/best/1/bin | 3.593e-24 (2.169e-24) | 1.028e-36 (1.453e-37) | 0.01163 (0.001763) |
| Schwefel | DE/rand/1/bin | 0.0001273 (0.0001273) | 0.0001443 (0.0001311) | 354.8 (128.9) |
| Schwefel | DE/best/1/bin | 82.91 (0.0001273) | 361.2 (296.1) | 897.8 (847.7) |
| Rastrigin | DE/rand/1/bin | 0.09985 (0.0001167) | 11.49 (10.58) | 22.02 (23.27) |
| Rastrigin | DE/best/1/bin | 0.796 (0.995) | 3.98 (3.482) | 14.04 (13.93) |


### Obrázkové výstupy
Konvergenční křivky zobrazují vývoj nejlepší hodnoty účelové funkce v závislosti na počtu ohodnocení ($10\,000$ evaluací).

<img src="results/sphere_graf.png" alt="Konvergenční graf pro funkci Sphere" width="70%">

*Obrázek 1: Průměrný konvergenční graf pro funkci Sphere.*

<img src="results/schwefel_graf.png" alt="Konvergenční graf pro funkci Schwefel" width="70%">

*Obrázek 2: Průměrný konvergenční graf pro funkci Schwefel.*

<img src="results/rastrigin_graf.png" alt="Konvergenční graf pro funkci Rastrigin" width="70%">

*Obrázek 3: Průměrný konvergenční graf pro funkci Rastrigin.*

<img src="results/jde_parametry.png" alt="Vývoj průměrných parametrů F a CR v jDE" width="90%">

*Obrázek 4: Vývoj průměrných hodnot $F$ a $CR$ v populaci jDE (průměr z 10 běhů).*


## Závěr
Z výsledků je vidět, že jDE je nejspolehlivější varianta, ale rozdíly mezi variantami jsou z velké části dány tím, jak dobře sedí pevně zvolené $F$, $CR$ a $NP$ na konkrétní funkci. Rand/1 a Best/1 jsou v hlavní tabulce spuštěny s $CR = 0.8$, které se ukázalo jako pro ně nevhodné.

**Sphere.** Nejlépe dopadl jDE (7.1·10⁻¹⁶), těsně před Rand/1 (1.6·10⁻¹⁴); obě křivky klesají v logaritmickém grafu téměř přímkou. Best/1 (1.2·10⁻²) je v prvních cca 2 000 ohodnoceních nejrychlejší, pak ale stagnuje, pravděpodobně kvůli ztrátě diverzity populace. Že jde hlavně o vliv $CR$, ukazuje tabulka ladění: při $CR = 0.5$ stejná strategie dosáhne 10⁻³⁶.

**Schwefel.** Tady se výsledky rozestoupí nejvíc: jDE našel globální optimum ve všech 10 bězích (0.0001275, což je díky zaokrouhlené konstantě hodnota samotného optima; směrodatná odchylka jen 5·10⁻⁷). Rand/1 (355) má obrovský rozptyl, nejlepší běh došel k 0.18, nejhorší jen k 982, takže medián (129) vypovídá lépe než průměr. Best/1 (898) uvázne zhruba po 1 500 ohodnoceních a ani nejlepší běh nešel pod 355.

**Rastrigin.** jDE (průměr 0.018, medián 2·10⁻⁴, nejhorší běh 0.17) je opět nejlepší a jeho křivka klesá až do konce rozpočtu, takže by se s dalšími ohodnoceními zlepšoval dál. Best/1 (14.0) stagnuje po cca 2 000 ohodnoceních a Rand/1 (22.0) klesá velmi pomalu, žádný z jeho běhů se nedostal pod 13.

**Vliv parametrů.** Nejcitlivější je práh křížení. Snížení $CR$ z 0.8 na 0.2 zlepší Rand/1 na Schwefelu z 355 na globální optimum (ve všech bězích) a na Rastriginu z 22.0 na 0.10; Best/1 na Sphere nejlépe funguje při $CR = 0.5$. jDE se k podobným hodnotám dostane samo: průměrné $CR$ klesne z 0.9 na ≈ 0.25–0.4 na Rastriginu a Schwefelu a na Sphere se drží kolem 0.5, průměrné $F$ klesne z 0.5 na ≈ 0.4. Velikost populace je kompromis mezi diverzitou a počtem generací: při 10 000 ohodnoceních má $NP = 100$ jen 100 generací, proto se Rand/1 a jDE zhorší (na Sphere z 10⁻¹⁴ resp. 10⁻²² při $NP = 20$ na 10⁻³ resp. 10⁻⁴), zatímco Best/1 s rostoucím $NP$ zlepšuje výsledky (Rastrigin 28.7 → 7.75). Zvolená hodnota $NP = 30$ je nejlepší pro jDE na Schwefelu a Rastriginu, pro Rand/1 a Best/1 optimální není.

**Shrnutí.** jDE vyhrává na Schwefelu a Rastriginu s odstupem několika řádů a na Sphere mírně, a to bez jakéhokoli ladění parametrů. Best/1 je zpočátku nejrychlejší, ale předčasně stagnuje; Rand/1 je pomalejší, ale spolehlivější. Po vyladění $CR$ se ale pořadí částečně mění: Rand/1 s $CR = 0.2$ se jDE na Schwefelu vyrovná a Best/1 s $CR = 0.5$ ho na Sphere dokonce překoná (10⁻³⁶ vs. 7·10⁻¹⁶). Výhoda jDE tedy spočívá hlavně v tom, že si vhodné parametry najde sám. 