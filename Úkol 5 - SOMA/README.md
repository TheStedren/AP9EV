# Úkol 5 – Self-Organizing Migrating Algorithm (SOMA)

## Zadání
Cílem úlohy je implementovat algoritmus SOMA (Self-Organizing Migrating Algorithm) ve třech variantách a experimentálně je porovnat na třech standardních benchmarkových funkcích (**Sphere**, **Schwefel**, **Rastrigin**) v dimenzi $D = 10$:
1. **All-To-Random** – každý jedinec migruje k náhodně vybranému jinému jedinci,
2. **All-To-Best** – každý jedinec (kromě nejlepšího) migruje k nejlepšímu jedinci populace,
3. **All-To-All** – každý jedinec migruje ke všem ostatním jedincům a jeho novou pozicí je nejlepší pozice nalezená na všech drahách.

Při migraci jedince ze startovní pozice $x_{start}$ k cíli $x_{cil}$ se na dráze ohodnotí pozice
$x_j(t) = x_{start,j} + (x_{cil,j} - x_{start,j}) \cdot t \cdot PRTVector_j$, $t = Step, 2 \cdot Step, \dots \le PathLength$,
a jedinec se přesune na nejlepší nalezenou pozici (pokud je lepší než startovní). $PRTVector$ se vytváří jednou pro každou migraci (složka se mění s pravděpodobností $PRT$, aspoň jedna se mění vždy). Složka, která by skončila mimo prohledávanou oblast, se nahradí náhodnou hodnotou z oblasti, takže se ohodnocují jen přípustné pozice. Cíle migrace se berou z populace na začátku migračního cyklu a všichni jedinci se aktualizují až na jeho konci. Kritériem ukončení je **10 000 ohodnocení** účelové funkce, každý experiment je vyhodnocen statisticky z **30 nezávislých běhů**.

## Spuštění

```bash
python main.py
```

Program spustí 30 běhů všech tří variant na třech 10D testovacích funkcích a do složky `results/` vygeneruje konvergenční grafy `sphere_graf.png`, `schwefel_graf.png` a `rastrigin_graf.png`, statistické výsledky `statistiky_soma.csv`, počty migračních cyklů `diagnostika_soma.csv` a tabulky vlivu parametrů `ladeni_np.csv`, `ladeni_prt.csv` a `ladeni_step.csv`.


## Shrnutí výsledků

### Tabulkové výstupy

#### Srovnání tří variant SOMA
Tabulka uvádí statistiky po vyčerpání 10 000 ohodnocení (minimální, maximální, průměrná hodnota, medián a směrodatná odchylka) napříč 30 běhy, $NP = 10$, $PathLength = 3$, $Step = 0.11$, $PRT = 0.1$. Kompletní data se generují do souboru `statistiky_soma.csv`. Globální optimum všech tří funkcí je 0 (u Schwefelovy funkce kvůli zaokrouhlené konstantě 418.9829 přesněji ≈ 1.27·10⁻⁴).

| Problém | Algoritmus | Nejlepší | Nejhorší | Průměr | Medián | Sm. odchylka |
|---|---|---:|---:|---:|---:|---:|
| Sphere | SOMA: All-To-Random | 2.641e-05 | 0.002495 | 0.0003736 | 0.0002046 | 0.0005079 |
| Sphere | SOMA: All-To-Best | 1.843e-06 | 0.0003829 | 7.599e-05 | 3.39e-05 | 9.286e-05 |
| Sphere | SOMA: All-To-All | 0.7941 | 5.17 | 2.682 | 2.605 | 1.108 |
| Schwefel | SOMA: All-To-Random | 0.07759 | 121.7 | 10.46 | 1.139 | 30.2 |
| Schwefel | SOMA: All-To-Best | 0.02287 | 128.5 | 28.32 | 0.2865 | 51.52 |
| Schwefel | SOMA: All-To-All | 296 | 1211 | 875.2 | 880.2 | 207 |
| Rastrigin | SOMA: All-To-Random | 0.009892 | 2.284 | 0.6001 | 0.3681 | 0.562 |
| Rastrigin | SOMA: All-To-Best | 0.01055 | 4.043 | 0.9856 | 1.01 | 0.9369 |
| Rastrigin | SOMA: All-To-All | 14.68 | 36.98 | 27.05 | 26.47 | 6.386 |

#### Migrační cykly
Tabulka uvádí pro různá $NP$ ve tvaru *ohodnocení na jeden cyklus / počet cyklů, které se vejdou do 10 000 ohodnocení*. Počet cyklů není celé číslo, protože poslední cyklus se zkrátí. Cena cyklu nezávisí na funkci.

| Algoritmus | NP = 5 | NP = 10 | NP = 20 | NP = 30 | NP = 50 |
|---|---:|---:|---:|---:|---:|
| SOMA: All-To-Random | 135 / 74.0 | 270 / 37.0 | 540 / 18.5 | 810 / 12.3 | 1350 / 7.4 |
| SOMA: All-To-Best | 108 / 92.5 | 243 / 41.1 | 513 / 19.5 | 783 / 12.7 | 1323 / 7.5 |
| SOMA: All-To-All | 540 / 18.5 | 2430 / 4.1 | 10260 / 1.0 | 23490 / 0.4 | 66150 / 0.2 |

#### Vliv velikosti populace NP
Průměr (medián v závorce) nejlepší hodnoty z 30 běhů po 10 000 ohodnoceních, $PRT = 0.1$, $Step = 0.11$. Hodnota $NP = 10$ odpovídá hlavní tabulce.

| Problém | Algoritmus | NP = 5 | NP = 10 | NP = 20 | NP = 30 | NP = 50 |
|---|---|---:|---:|---:|---:|---:|
| Sphere | SOMA: All-To-Random | 2.817e-05 (2.293e-08) | 0.0003736 (0.0002046) | 0.08593 (0.05873) | 0.588 (0.5213) | 2.589 (2.321) |
| Sphere | SOMA: All-To-Best | 3.847e-07 (2.515e-08) | 7.599e-05 (3.39e-05) | 0.027 (0.01804) | 0.2459 (0.1986) | 1.74 (1.716) |
| Sphere | SOMA: All-To-All | 0.002861 (0.001491) | 2.682 (2.605) | 21.48 (21.66) | 21.33 (19.48) | 22.3 (23.11) |
| Schwefel | SOMA: All-To-Random | 78.96 (118.4) | 10.46 (1.139) | 110.6 (111.3) | 391.9 (411.9) | 903.3 (853) |
| Schwefel | SOMA: All-To-Best | 152.7 (118.4) | 28.32 (0.2865) | 60.82 (43.08) | 258.9 (271.8) | 763 (766.8) |
| Schwefel | SOMA: All-To-All | 70.5 (7.368) | 875.2 (880.2) | 2173 (2197) | 2266 (2267) | 2273 (2281) |
| Rastrigin | SOMA: All-To-Random | 1.865 (0.995) | 0.6001 (0.3681) | 5.391 (5.309) | 12.28 (12.52) | 24.17 (23.78) |
| Rastrigin | SOMA: All-To-Best | 2.59 (1.99) | 0.9856 (1.01) | 3.117 (2.954) | 8.255 (8.519) | 22.55 (22.32) |
| Rastrigin | SOMA: All-To-All | 1.744 (1.371) | 27.05 (26.47) | 84.07 (82.16) | 85.25 (86.97) | 83.27 (84.37) |

#### Vliv pravděpodobnosti změny složky PRT
Průměr (medián v závorce) nejlepší hodnoty z 30 běhů po 10 000 ohodnoceních, $NP = 10$, $Step = 0.11$. Hodnota $PRT = 0.1$ odpovídá hlavní tabulce.

| Problém | Algoritmus | PRT = 0.1 | PRT = 0.3 | PRT = 0.5 | PRT = 0.9 |
|---|---|---:|---:|---:|---:|
| Sphere | SOMA: All-To-Random | 0.0003736 (0.0002046) | 0.008597 (0.004091) | 0.0403 (0.01815) | 0.9614 (0.8749) |
| Sphere | SOMA: All-To-Best | 7.599e-05 (3.39e-05) | 0.000226 (8.067e-05) | 0.005908 (0.001042) | 0.6872 (0.3987) |
| Sphere | SOMA: All-To-All | 2.682 (2.605) | 1.207 (1.237) | 0.693 (0.6085) | 1.237 (1.102) |
| Schwefel | SOMA: All-To-Random | 10.46 (1.139) | 57.34 (11.03) | 133.6 (123.6) | 640.6 (673.7) |
| Schwefel | SOMA: All-To-Best | 28.32 (0.2865) | 263.9 (236.9) | 495.5 (443.7) | 1140 (1111) |
| Schwefel | SOMA: All-To-All | 875.2 (880.2) | 644 (625.7) | 620.7 (641.2) | 868 (873.7) |
| Rastrigin | SOMA: All-To-Random | 0.6001 (0.3681) | 1.62 (1.213) | 3.126 (3.064) | 14.78 (14.65) |
| Rastrigin | SOMA: All-To-Best | 0.9856 (1.01) | 5.347 (4.985) | 11.65 (10.45) | 28.25 (26.05) |
| Rastrigin | SOMA: All-To-All | 27.05 (26.47) | 18.82 (18.77) | 17.33 (17.68) | 22.64 (23.97) |

#### Vliv délky kroku Step
Průměr (medián v závorce) nejlepší hodnoty z 30 běhů po 10 000 ohodnoceních, $NP = 10$, $PRT = 0.1$. Počet kroků na dráze je pro $Step = 0.11$ 27, pro $0.33$ 9, pro $0.55$ 5 a pro $1.1$ 2. Hodnota $Step = 0.11$ odpovídá hlavní tabulce.

| Problém | Algoritmus | Step = 0.11 | Step = 0.33 | Step = 0.55 | Step = 1.1 |
|---|---|---:|---:|---:|---:|
| Sphere | SOMA: All-To-Random | 0.0003736 (0.0002046) | 3.912e-11 (1.057e-11) | 1.881e-17 (7.544e-18) | 1.81e-25 (2.013e-27) |
| Sphere | SOMA: All-To-Best | 7.599e-05 (3.39e-05) | 4.893e-12 (6.027e-13) | 1.741e-20 (4.813e-21) | 5.992e-33 (2.992e-35) |
| Sphere | SOMA: All-To-All | 2.682 (2.605) | 0.0256 (0.02232) | 0.0001592 (0.0001399) | 3.681e-08 (1.613e-08) |
| Schwefel | SOMA: All-To-Random | 10.46 (1.139) | 19.74 (0.0001273) | 3.948 (0.0001273) | 31.58 (0.0001273) |
| Schwefel | SOMA: All-To-Best | 28.32 (0.2865) | 109.9 (118.4) | 27.64 (0.0001273) | 121.7 (118.4) |
| Schwefel | SOMA: All-To-All | 875.2 (880.2) | 29.89 (23.53) | 14.81 (1.873) | 26.98 (0.0002903) |
| Rastrigin | SOMA: All-To-Random | 0.6001 (0.3681) | 1.26 (0.995) | 0.6135 (0.178) | 2.853 (2.985) |
| Rastrigin | SOMA: All-To-Best | 0.9856 (1.01) | 3.449 (2.985) | 2.897 (2.489) | 9.185 (8.457) |
| Rastrigin | SOMA: All-To-All | 27.05 (26.47) | 3.305 (3.085) | 1.146 (1.221) | 2.07 (1.99) |


### Obrázkové výstupy
Konvergenční křivky zobrazují vývoj nejlepší hodnoty účelové funkce v závislosti na počtu ohodnocení ($10\,000$ evaluací). Každá křivka je průměr z 30 běhů. Osa y je logaritmická.

<img src="results/sphere_graf.png" alt="Konvergenční graf pro funkci Sphere" width="70%">

*Obrázek 1: Průměrný konvergenční graf pro funkci Sphere.*

<img src="results/schwefel_graf.png" alt="Konvergenční graf pro funkci Schwefel" width="70%">

*Obrázek 2: Průměrný konvergenční graf pro funkci Schwefel.*

<img src="results/rastrigin_graf.png" alt="Konvergenční graf pro funkci Rastrigin" width="70%">

*Obrázek 3: Průměrný konvergenční graf pro funkci Rastrigin.*


## Závěr
Z výsledků je vidět, že pořadí variant SOMA se mezi funkcemi mění, ale All-To-All je při zvoleném nastavení na všech funkcích nejhorší. Hlavním důvodem není samotná strategie, ale cena migrace při omezeném počtu ohodnocení. Výsledky navíc silně závisejí na parametrech $NP$, $PRT$ a $Step$.

**Sphere.** Na funkci Sphere dopadl nejlépe All-To-Best (průměr 7.6·10⁻⁵). Následuje All-To-Random (3.7·10⁻⁴) a s velkým odstupem All-To-All (2.7). Sphere je unimodální funkce, proto vede strategie, která míří k nejlepšímu jedinci. Podle grafu jsou křivky All-To-Best a All-To-Random zpočátku téměř shodné. All-To-Best se od All-To-Random začíná oddělovat po cca 4 000 ohodnoceních. Křivka All-To-All klesá po celou dobu pomalu a na konci stále klesá. Příčinou je pravděpodobně cena migrace. Jeden cyklus All-To-All stojí při $NP = 10$ 2430 ohodnocení a za 10 000 ohodnocení proběhne jen 4.1 cyklu. U All-To-Best stojí cyklus 243 ohodnocení a proběhne 41.1 cyklu, u All-To-Random 270 ohodnocení a 37.0 cyklu.

**Schwefel.** Na Schwefelově funkci má lepší průměr All-To-Random (10.5) než All-To-Best (28.3). Mediány jsou opačné (1.14 u All-To-Random a 0.29 u All-To-Best). Průměry jsou výrazně vyšší než mediány, takže je pravděpodobně ovlivňují jednotlivé běhy, které uvízly v lokálním optimu (nejhorší běh má 121.7 u All-To-Random a 128.5 u All-To-Best). Podle grafu jsou obě křivky do cca 7 500 ohodnocení téměř shodné. All-To-Best pak stagnuje kolem 28, zatímco All-To-Random klesá až k 10. All-To-All (průměr 875) je opět nejhorší.

**Rastrigin.** Na Rastriginově funkci má nejlepší průměr All-To-Random (0.60, medián 0.37). Následuje All-To-Best (0.99, medián 1.01) a All-To-All (27.05). Podle grafu je All-To-Best do cca 9 000 ohodnocení mírně před All-To-Random. Potom ho All-To-Random předběhne a klesá až do konce. All-To-All klesá po celou dobu a na konci stále klesá.

**Vliv populace.** Při pevném počtu ohodnocení znamená větší populace méně migračních cyklů. U All-To-Random a All-To-Best se výsledky na Sphere zlepšují s klesajícím $NP$. Pro $NP = 5$ vychází 2.8·10⁻⁵ a 3.8·10⁻⁷, pro $NP = 50$ jen 2.6 a 1.7. Na Schwefelu a Rastriginu je u těchto dvou variant nejlepší $NP = 10$ (Schwefel 10.5 a 28.3, Rastrigin 0.60 a 0.99). Pro $NP = 5$ jsou výsledky horší (Schwefel 79.0 a 152.7, Rastrigin 1.9 a 2.6). Malá populace má pravděpodobně málo diverzity, velká zase málo cyklů. All-To-All je nejlepší pro $NP = 5$. Na Schwefelu (70.5) i Rastriginu (1.7) je pro $NP = 5$ lepší než oba ostatní. Pro $NP = 5$ stihne 18.5 cyklu. Pro $NP$ od 20 výš se vejde nejvýše jeden cyklus (1.0 pro $NP = 20$, 0.4 pro $NP = 30$ a 0.2 pro $NP = 50$). Zvolená hodnota $NP = 10$ je tedy kompromis. Pro Sphere i pro All-To-All by byla lepší menší populace.

**Vliv PRT.** Pro All-To-Random a All-To-Best je na všech funkcích nejlepší nejmenší $PRT = 0.1$. Se zvyšujícím se $PRT$ se výsledky zhoršují (Rastrigin, All-To-Best: 0.99 pro $PRT = 0.1$ a 28.3 pro $PRT = 0.9$). Nízké $PRT$ znamená, že se při jedné migraci mění jen málo souřadnic. To je pravděpodobně výhodné, protože všechny tři testovací funkce jsou separabilní. All-To-All je naopak nejlepší pro $PRT = 0.5$ (Sphere 0.69, Schwefel 621, Rastrigin 17.3). Důvodem je pravděpodobně to, že při malém počtu cyklů potřebuje větší kroky.

**Vliv kroku.** Největší vliv má délka kroku $Step$. Větší krok znamená méně ohodnocení na jednu dráhu, a tedy více migračních cyklů. Na Sphere se všechny varianty s rostoucím krokem zlepšují (All-To-Best: 7.6·10⁻⁵ pro $Step = 0.11$ a 6.0·10⁻³³ pro $Step = 1.1$; All-To-All: 2.7 a 3.7·10⁻⁸). All-To-All profituje nejvíc. Pro $Step = 0.33$ už není na Rastriginu nejhorší (3.3 oproti 3.4 u All-To-Best) a pro $Step = 1.1$ má nejlepší průměr na Schwefelu (27.0) i Rastriginu (2.1). Na Schwefelu je u All-To-Random medián 0.0001273 pro $Step$ 0.33, 0.55 i 1.1, což odpovídá globálnímu optimu. Hodnota 118.4 se opakuje jako medián u více nastavení (například All-To-Best pro $Step$ 0.33 a 1.1 nebo oba algoritmy pro $NP = 5$), pravděpodobně jde o stejné lokální optimum. Na Rastriginu není závislost monotónní (All-To-Random: 0.60, 1.26, 0.61 a 2.9).

**Shrnutí.** Při zvoleném klasickém nastavení je na unimodální Sphere nejlepší All-To-Best a na multimodálních funkcích All-To-Random, kdežto All-To-All je kvůli ceně migrace nejhorší. Výsledky silně závisejí na $NP$, $PRT$ a $Step$. Největší zlepšení přináší větší krok. All-To-All z něj profituje nejvíc a při $Step = 1.1$ je na Schwefelu a Rastriginu podle průměru nejlepší. Výsledky pocházejí z 30 běhů s jednou sadou náhodných čísel, proto je třeba menší rozdíly mezi variantami brát s rezervou.