# Simulation numérique de l'attracteur de Hénon (C / Python)

Étude numérique du système dynamique de Hénon : visualisation de l'attracteur, sensibilité aux conditions initiales (exposant de Lyapunov), comparaison de quatre régimes dynamiques et animations discrètes.

## Utilisation assumée de l'intelligence artificielle

Dans un souci de transparence, j'ai eu largement recours à un assistant d'intelligence artificielle pour la rédaction du code de ce projet. J'ai défini les objectifs, l'orientation de la modélisation et les idées de visualisation — notamment le principe d'animations paramétrables suivant deux trajectoires discrètes — et utilisé l'IA comme outil d'exécution pour implémenter les tâches demandées. L'ensemble du code et des résultats présentés a été intégralement relu, vérifié et compris : je suis en mesure de tout expliquer sans l'aide de l'IA.

## 1. Modèle mathématique

L'application de Hénon, introduite par Michel Hénon en 1976 comme modèle discret simplifié issu de ses travaux en dynamique galactique (Hénon-Heiles, 1964), est définie par :

$$
\begin{cases}
x_{n+1} = 1 - a x_n^2 + y_n \\
y_{n+1} = b x_n
\end{cases}
$$

Le déterminant de la matrice jacobienne vaut $-b$. Pour $|b| < 1$ (ici $b = 0.3$), le système est dissipatif : les aires de l'espace des phases se contractent d'un facteur $0.3$ à chaque itération.

![Attracteur de Hénon](assets/henon_attractor.png)

## 2. Choix technique (C pour le calcul, Python pour l'analyse)

Les scripts d'analyse, de tracé et d'animation sont écrits en Python (`numpy`, `matplotlib`). La génération des trajectoires longues (jusqu'à 10 millions d'itérations) est déportée dans un solveur C (`src/henon_solver.c`) pour réduire le temps de calcul d'un facteur ~18 par rapport à une boucle Python native et éviter l'écriture de fichiers texte volumineux.

Points d'implémentation dans `src/henon_solver.c` :
* **Suppression du transitoire (*burn-in*) :** les 1 000 premières itérations sont exécutées avant le début de l'enregistrement afin de laisser la trajectoire rejoindre son régime asymptotique.
* **Sécurité contre la divergence :** arrêt de la boucle si $|x| > 10$ ou $|y| > 10$ pour éviter les débordements flottants (`Inf` / `NaN`) hors du bassin d'attraction.
* **Export binaire (`fwrite`) :** écriture directe des `double` IEEE 754 dans `data/*.bin`, relus ensuite en Python avec `np.fromfile(..., dtype=np.float64)`.

## 3. Résultats numériques

### Régimes selon le paramètre a (b = 0.3)

Pour chaque valeur de $a$, le plus grand exposant de Lyapunov $\lambda$ a été calculé numériquement sur $10^5$ itérations après 10 000 itérations de transitoire :

| Paramètres | Régime observé | Points distincts | Exposant de Lyapunov |
| :--- | :--- | :---: | :---: |
| $a = 0.2$, $b = 0.3$ | Point fixe stable | 1 | $-0.214$ |
| $a = 1.0$, $b = 0.3$ | Orbite périodique (période 4) | 4 | $-0.161$ |
| $a = 1.3$, $b = 0.3$ | Fenêtre périodique (période 7) | 7 | $-0.238$ |
| $a = 1.4$, $b = 0.3$ | Attracteur étrange chaotique | $\infty$ | $+0.420$ |

![Comparaison des 4 régimes](assets/henon_regimes.png)

Le cas $a = 1.3$ est notable : bien que le système soit déjà entré dans le chaos pour des valeurs de $a$ légèrement inférieures, une **fenêtre périodique stable de période 7** ($\lambda < 0$) réapparaît avant le retour au chaos à $a = 1.4$, de manière analogue aux fenêtres périodiques de la suite logistique.

### Sensibilité aux conditions initiales (a = 1.4, b = 0.3)

Deux trajectoires partent de $(0.1, 0.1)$ et $(0.1 + 10^{-12}, 0.1)$.

![Divergence exponentielle](assets/henon_divergence.png)

* **Croissance exponentielle ($0 \le n \le 60$) :** la distance euclidienne $\Delta_n$ croît comme $\varepsilon e^{\lambda n}$ avec $\lambda \approx 0.42$.
* **Saturation ($n > 60$) :** $\Delta_n$ atteint un plateau d'ordre $\mathcal{O}(1)$ correspondant à la taille finie de l'attracteur. Au-delà de cet horizon (~60 itérations pour $\varepsilon = 10^{-12}$), la position individuelle n'est plus prévisible, bien que les deux trajectoires restent confinées sur le même attracteur.

![Superposition des trajectoires](assets/henon_superposition.png)

### Animations discrètes : chaos vs fenêtre périodique

Le script `scripts/animate_divergence.py` anime les sauts discrets de deux trajectoires (avec une traînée éphémère) en parallèle de la courbe $\Delta_n$ :

* **Régime chaotique ($a = 1.4$, $\varepsilon = 10^{-12}$) :** les deux points semblent confondus pendant les premières dizaines d'itérations avant de se séparer brutalement sur l'attracteur.

![Animation chaos a=1.4](assets/henon_anim_a1.4.gif)

* **Fenêtre périodique, perturbation locale ($a = 1.3$, *burn-in* de 2 000 itérations, $\varepsilon = 10^{-3}$) :** la perturbation est contractée exponentiellement jusqu'à la fusion complète en phase ($\Delta_{150} = 0$).

![Animation période 7 point proche](assets/henon_anim_a1.3_proche.gif)

* **Fenêtre périodique, départ éloigné ($a = 1.3$, second point en $(-0.5, 0.2)$) :** le second point est aspiré sur les 7 mêmes sommets du cycle (distance au cycle nulle à $n = 200$), mais avec un déphasage permanent par rapport au premier ($\Delta_{200} \approx 1.22$).

![Animation période 7 point éloigné](assets/henon_anim_a1.3_loin.gif)

## 4. Benchmark C vs Python (N = 10 000 000 itérations)

Mesures réalisées sur un processeur AMD Ryzen 9 5900X (Ubuntu sous WSL2, exécution monocœur, compilation `gcc -Wall -Wextra -O3 -march=native`) :

| Implémentation | Temps mesuré | Rapport | État final |
| :--- | :---: | :---: | :---: |
| C — Calcul seul | `0.0218 s` | ×17.9 | `(0.9194, -0.1610)` |
| C — Calcul + écriture binaire (160 Mo) | `0.2641 s` | ×1.5 | `(0.9194, -0.1610)` |
| Python 3 — Boucle native | `0.3900 s` | ×1.0 | `(1.2231, 0.0331)` |

*Remarque sur les états finaux différents :* malgré le même point de départ et la précision 64 bits (`double`), `-O3 -march=native` autorise l'usage d'instructions FMA (un seul arrondi sur `a * x * x + y`) alors que Python effectue des arrondis séparés. Cet écart d'ordre $10^{-16}$ suffit, par sensibilité aux conditions initiales, à séparer les deux trajectoires au bout d'environ 85 itérations.

## 5. Compilation et exécution

```bash
# Compilation du moteur C
make clean && make

# Génération des fichiers binaires dans data/ et benchmark C
./bin/henon_sim

# Benchmark Python comparatif
python3 scripts/benchmark_python.py

# Génération des figures statiques dans assets/
python3 scripts/plot_henon.py
python3 scripts/plot_divergence.py
python3 scripts/plot_superposition.py
python3 scripts/plot_regimes.py

# Génération des animations discrètes dans assets/
python3 scripts/animate_divergence.py --a 1.4 --eps 1e-12 --steps 100 --trail 5 --fps 4 --out assets/henon_anim_a1.4.gif
python3 scripts/animate_divergence.py --a 1.3 --burn 2000 --eps 1e-3 --steps 150 --trail 7 --fps 5 --out assets/henon_anim_a1.3_proche.gif
python3 scripts/animate_divergence.py --a 1.3 --burn 2000 --x2 -0.5 --y2 0.2 --steps 200 --trail 7 --fps 5 --out assets/henon_anim_a1.3_loin.gif
```
