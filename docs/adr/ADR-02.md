# ADR-02 : Décisions sur les règles de validation

- **Date** : 2026-11-18 (rédigé le 2026-12-18)
- **Statut** : acceptée
- **Auteurs** : Membre A, Membre B (binôme B45)
- **Liens** : US-03, US-04, US-05, US-06b ; CA-03.1 à CA-03.3, CA-04.1, CA-05.1 à CA-05.3, CA-06.1 ; lignes 6, 7 et 8 de la table de décision (`rendus/R2.md`) ; `src/regles.py` ; MR !4

## Contexte

Le sujet fixe l'unanimité au premier tour puis la règle choisie (nous avons implémenté la règle stricte et la médiane), mais ne dit rien de trois cas rencontrés en écrivant la table de décision : une médiane qui tombe entre deux cartes, la carte « ? » et la carte café jouée par une partie des joueurs seulement. L'estimation finale doit rester une carte du paquet.

## Options envisagées

1. **Médiane paire** : (a) moyenne des deux valeurs centrales, simple mais donne des valeurs hors paquet (3 et 5 donnent 4) ; (b) carte inférieure, optimiste ; (c) **carte supérieure**, prudente et toujours dans le paquet.
2. **Carte « ? »** : (a) la compter comme un désaccord à tous les tours, ce qui peut bloquer l'équipe indéfiniment ; (b) **l'ignorer dans la médiane à partir du tour 2**, et relancer un tour si personne n'a posé de carte numérique.
3. **Carte café** : (a) pause dès qu'un joueur la pose ; (b) **pause seulement si tous la posent** ; isolée, elle compte comme un désaccord au tour 1 et est ignorée dans la médiane ensuite.

## Décision

Nous retenons 1c, 2b et 3b. Une médiane paire prend la carte supérieure des deux valeurs centrales (ligne 6 : `2, 3, 5, 8, ?` donne 5) ; « ? » est ignorée à partir du tour 2, et un tour sans aucune carte numérique est rejoué (ligne 7) ; seul un café unanime déclenche `pause_cafe` et la sauvegarde (ligne 8).

## Conséquences

- Positives : l'estimation est toujours une carte du paquet ; un joueur indécis ne bloque pas l'équipe ; chaque décision a un test nommé avec son critère (`test_CA_05_1`, `test_CA_05_3`, `test_CA_06_1`).
- **Négatives** : arrondir vers le haut peut surestimer une fonctionnalité ; ignorer « ? » valide une estimation sans l'avis de ce joueur ; en règle stricte, un « ? » isolé bloque le tour jusqu'à ce qu'il change d'avis.
- Ce qui nous ferait revenir sur cette décision : des estimations jugées trop hautes en sprint review (on passerait à la carte inférieure ou à la carte la plus proche de la moyenne), ou l'ajout de la majorité absolue, qui demanderait de redéfinir le rôle de « ? ».
