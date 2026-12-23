# Reel specs. Times are in the source clip's seconds.
# piece: clip, a, b, vo (voice-over: picture must be covered by pics), keep (no silence trimming),
#        caps: list of chunks ("text with *highlight*" auto-aligned on whisper words, or (t, text); "" = no caption),
#        pics: (s0, s1, broll clip, broll in[, nat dB or None[, dict(z, fx, fy) framing]])
END1 = ('ON VOUS<br><span class=y>ATTEND !</span>', 'BRUXELLES · HALAL · DEPUIS 1999')
REELS = {
 'depuis1999': dict(out='Tonton-Chami-1-Depuis-1999.mp4', music='boom-bap',
  hook=('DEPUIS<br><span class=y>1999</span>', 2.2),
  pieces=[
   dict(clip=817, a=0.97, b=5.20, caps=['Eh ouais !', 'Ce fast-food', 'il est plus *vieux*', 'que les *2000*', 'qui regardent cette vidéo !'], pics=[(2.2, 3.05, 790, 0.8)]),
   dict(clip=815, a=1.95, b=10.35, caps=['Bienvenue au *Tonton Chami*', "Ici c'est le fast-food", 'qui date depuis *1999*', 'le premier fast-food *halal*', 'à *Bruxelles*'],
        pics=[(4.0, 6.0, 786, 6.5), (6.0, 7.0, 845, 1.0, -20), (7.0, 10.35, 789, 1.0)]),
   dict(clip=818, a=1.25, b=4.45, caps=['Mais depuis un an et demi', "c'est une *nouvelle gérance*", 'qui a repris le magasin'], pics=[(('c', 2), ('c', 3), 794, 0.5)]),
   dict(clip=818, a=7.08, b=9.12, caps=['Mais les *recettes*', 'sont restées exactement', 'les *mêmes*'], pics=[(('c', 0), ('c', 1), 766, 3.0, -18), (('c', 1), ('c', 2), 844, 0.5, -18), (('c', 2), ('c', 3), 764, 2.2)]),
   dict(clip=818, a=9.28, b=10.45, caps=['Viens, je te montre', "l'*intérieur* du magasin"]),
   dict(clip=821, a=10.0, b=13.98, vo=True, caps=["Regardez-moi l'intérieur", 'du resto', 'on dirait vraiment', 'un concept à l\'*américaine*'],
        pics=[(10.0, 11.75, 793, 0.3), (11.75, 12.7, 792, 1.0), (12.7, 13.98, 794, 1.5)]),
   dict(clip=821, a=59.79, b=62.74, vo=True, caps=['Même une *salle à l\'étage*', 'qui est *incroyablement grande*'], pics=[(59.79, 61.2, 811, 6.0), (61.2, 62.74, 793, 3.4)]),
   dict(clip=821, a=62.79, b=65.78, vo=True, caps=['avec une *plaine de jeux*', 'pour les *enfants*'], pics=[(62.79, 63.8, 795, 0.5), (63.8, 64.8, 797, 31.4), (64.8, 65.78, 803, 0.2)]),
   dict(clip=821, a=68.82, b=70.78, vo=True, caps=['Bon, on vous attend', 'au *Tonton Chami* !'], pics=[(68.82, 70.78, 791, 0.3)]),
  ],
  tags=[(1, 7.0, 10.35, '1<sup style="font-size:.6em">ER</sup> FAST-FOOD HALAL'), (2, 2.6, 4.45, 'NOUVELLE GÉRANCE'), (3, 7.08, 9.12, 'MÊMES RECETTES')],
  dn=True, tail=(789, 3.0), end=END1),

 'la-carte': dict(out='Tonton-Chami-2-La-carte.mp4', music=None,
  hook=('TU SAIS PAS<br>QUOI <span class=y>PRENDRE ?</span>', 2.2),
  pieces=[
   dict(clip=822, a=0.0, b=5.95, caps=['Bienvenue chez *Tonton Chami*', "aujourd'hui je vous présente", 'la *carte*'], pics=[(4.16, 5.16, 786, 7.0), (5.16, 5.95, 788, 0.5)]),
   # MTM: no rushes of this sandwich were filmed, so he stays on screen
   dict(clip=822, a=6.0, b=11.02, gate=18, gap=35, tail=20, head=8, caps=['Ici on a le *MTM*', "personnellement c'est un de mes *favoris*", 'bien chargé, bien garni, *bœuf*']),
   dict(clip=822, a=16.5, b=20.25, gate=18, gap=35, tail=20, head=8, caps=[(16.5, '*Triple bœuf*'), (18.0, '*galette de pomme de terre*'), (19.05, '*magnifique*')]),
   dict(clip=822, a=20.25, b=22.2, gate=18, gap=35, tail=20, head=8, caps=['Ici on a le *Veggie*'], pics=[(21.15, 22.2, 829, 0.3, None, dict(z=1.2, fy=1.0))]),
   # London Chicken = the galette with tenders, cheddar, white sauce and fries (rushes 770 and 760)
   dict(clip=822, a=26.55, b=35.95, gate=18, gap=35, tail=20, head=8, caps=['ici on a le *London Chicken*', 'une bonne *galette* bien garnie', 'avec des *tenders*', 'la *sauce cheddar*',
        'et une bonne sauce *bien sucrée* en plus'], pics=[(('c', 1), ('c', 2), 770, 2.5, None, dict(z=1.2, fy=1.0)),
        (('c', 2), ('c', 3), 760, 3.6, None, dict(z=1.2, fy=1.0)), (('c', 3), ('c', 4), 770, 6.0, None, dict(z=1.2, fy=1.0)), (('c', 4), ('c', 5), 760, 0.3, None, dict(z=1.2, fy=1.0))]),
   # Spicy Arabica: no rushes, he stays on screen; flags on "mes origines"
   dict(clip=823, a=2.33, b=8.15, gate=18, gap=35, tail=20, head=8, caps=['Il y a le *Spicy Arabica*', 'qui me fait penser à mes *origines*', 'Sinon, il y a des *tacos*', 'des *burgers*', 'des *tenders*'],
        pics=[(('c', 2), ('c', 3), 848, 3.8, None, dict(z=1.2, fy=1.0)), (('c', 3), ('c', 4), 835, 4.0, None, dict(z=1.2, fy=1.0)), (('c', 4), ('c', 5), 851, 0.0)]),
   dict(clip=823, a=8.48, b=11.2, gate=18, gap=35, tail=20, head=8, caps=['Bref, pour *tous les goûts*', 'venez vous *péter le bide*', 'chez *Tonton Chami* !'], pics=[(8.48, 9.5, 806, 2.0)]),
   # in front of the restaurant
   dict(clip=773, a=0.0, b=7.9, gate=18, gap=35, tail=20, head=8,
        caps=[(0.0, '*1999* !'), 'Tonton Chami a ouvert ses portes', 'sur *Bruxelles*', 'les premiers *fast-food halal*', 'dans tout *Bruxelles*, les *kheys* !'],
        pics=[(('c', 2), ('c', 3), 793, 0.3), (('c', 3), ('c', 4), 845, 1.0, -20)]),
  ],
  names=[(1, 6.0, 9.0, 'LE MTM'), (3, 20.25, 22.2, 'LE VEGGIE'), (4, 26.55, ('c', 1), 'LONDON CHICKEN'), (5, 2.33, 3.55, 'SPICY ARABICA')], rnn=True,
  flags=[(5, 3.58, 5.36)], tags=[(7, 5.0, 7.9, '1<sup style="font-size:.6em">ER</sup> FAST-FOOD HALAL')],
  tail=(786, 8.0), end=('ON VOUS<br><span class=y>ATTEND !</span>', 'BURGERS · TACOS · TENDERS')),

 'buffalo-smash': dict(out='Tonton-Chami-3-Buffalo-Smash.mp4', music='boom-bap',
  hook=('LE <span class=y>BEST-SELLER</span>', 1.4),
  pieces=[
   dict(clip=782, a=0.1, b=3.15, caps=["Aujourd'hui je vais vous présenter", 'le *best-seller*', 'de chez *Tonton Chami*'], pics=[(0.1, 1.47, 789, 3.0), (2.0, 3.15, 790, 1.0)]),
   dict(clip=782, a=3.15, b=9.85, caps=["C'est le *Buffalo Smash*", "c'est un *pain naan*", '*3 viandes*', '*3 fromages*'],
        pics=[(3.15, 5.16, 769, 17.0), (5.16, 6.66, 765, 0.0), (6.66, 7.74, 844, 0.5, -18), (7.74, 8.9, 769, 0.3), (8.9, 9.85, 785, 4.0)]),
   dict(clip=784, a=0.0, b=2.62, vo=True, caps=["Regardez-moi l'intérieur", 'on dirait un *décor*', 'on est aux *States* frère !'], pics=[(0.0, 1.44, 793, 0.3), (1.44, 2.62, 792, 1.0)]),
   dict(clip=784, a=3.4, b=5.0, caps=['On va *déguster* ce burger ensemble']),
   dict(clip=784, a=8.6, b=11.2, keep=True, caps=[]),
   dict(clip=784, a=17.2, b=18.3, caps=['Il est un peu *sucré* comme ça']),
   dict(clip=784, a=19.45, b=22.3, caps=['Pour ceux qui kiffent', 'le *sucré-salé* les gars', "c'est une *vraie pépite* !"]),
  ],
  names=[(1, 3.15, 5.1, 'BUFFALO SMASH')],
  tail=(785, 1.5), end=('VIENS<br><span class=y>GOÛTER !</span>', "LE BUFFALO SMASH T'ATTEND")),

 'plaine-de-jeux': dict(out='Tonton-Chami-4-Plaine-de-jeux.mp4', music='bali',
  hook=('<span style="font-size:104px">UN FAST-FOOD<br>AVEC UNE <span class=y>PLAINE<br>DE JEUX</span> ?!</span>', 2.4),
  pieces=[
   dict(clip=797, a=22.3, b=24.42, keep=True, caps=['Bien évidemment, les *enfants*', 'on a aussi *pensé à vous*'], pics=[(22.2, 23.0, 803, 0.0)]),
   dict(clip=797, a=24.65, b=28.85, keep=True, caps=['Ici, chez *Tonton Chami*', 'à *Anneessens*', 'il est possible de *réserver*', 'la *plaine de jeux*']),
   dict(clip=797, a=29.35, b=32.6, keep=True, caps=['Et il est aussi possible', 'de venir *kiffer* comme ça', 'Moi, je suis reparti *kiffer* !']),
   dict(clip=812, a=15.35, b=19.65, vo=True, caps=['Regardez-moi cette *plaine de jeux*', 'elle est *immense*', 'il y a moyen de faire', 'de tout et de *n\'importe quoi*'],
        pics=[(15.35, 17.6, 802, 0.0), (17.6, 19.65, 805, 3.0)]),
   dict(clip=812, a=20.0, b=24.4, vo=True, caps=["Ici je peux m'entraîner", 'à la *boxe*', "ici je peux m'entraîner", 'à la *gymnastique*', 'ici je peux faire', 'des *roulés-boulés*'],
        pics=[(20.0, 21.05, 799, 0.0), (21.05, 22.95, 800, 0.6), (22.95, 24.4, 801, 4.5)]),
   dict(clip=812, a=25.05, b=27.95, vo=True, caps=['Et là, vous voyez', "ça c'est le *toboggan de la mort* !"], pics=[(25.05, 27.95, 803, 0.0)]),
   dict(clip=813, a=3.8, b=9.9, caps=['Il y a également', "une *salle à l'étage*", 'où tu peux venir *réserver*', 'pour tes *anniversaires*', 'ou des *événements*'], pics=[(('c', 1), ('c', 2), 811, 6.0)]),
   dict(clip=814, a=6.95, b=10.85, caps=['La salle, elle est *immense*', 'donc les gars', 'à vos *réservations* !']),
  ],
  tags=[(6, 7.9, 9.9, 'ANNIVERSAIRES · ÉVÉNEMENTS')],
  tail=(798, 0.5), end=('RÉSERVEZ<br><span class=y>VOTRE FÊTE !</span>', "PLAINE DE JEUX · SALLE À L'ÉTAGE")),

 'le-patron': dict(out='Tonton-Chami-5-Le-patron.mp4', music='bali', mus_under=-25, mus_free=-21,
  hook=('', 0.05),   # v2 (user): no captions, no text on the sketch - only the logo on the end card
  pieces=[
   dict(clip=811, a=10.0, b=33.38, keep=True),
  ],
  tail=(793, 0.3), end=('', '')),

 'facade': dict(out='Tonton-Chami-6-Devant-le-magasin.mp4', music=None, rnn=True,
  hook=('', 0.05),
  pieces=[
   dict(clip=773, a=0.0, b=7.9, gate=18, gap=35, tail=20, head=8,
        caps=[(0.0, '*1999* !'), 'Tonton Chami a ouvert ses portes', 'sur *Bruxelles*', 'les premiers *fast-food halal*', 'dans tout *Bruxelles*, les *kheys* !'],
        pics=[(('c', 2), ('c', 3), 793, 0.3), (('c', 3), ('c', 4), 845, 1.0, -20)]),
  ],
  tags=[(0, 5.0, 7.9, '1<sup style="font-size:.6em">ER</sup> FAST-FOOD HALAL')],
  tail=(791, 0.3), end=END1),
 'voix-off': dict(out='Tonton-Chami-9-Voix-off.mp4', music=None, dn=True, rnn=True,
  # v2 (user): none of reel 1's voice-over; his own unused lines (pitch-checked, not the person feeding the script), best inserts, quick cuts
  hook=('ON DIRAIT<br>LES <span class=y>STATES</span> !', 2.0),
  pieces=[
   dict(clip=784, a=0.0, b=2.62, vo=True, caps=["Regardez-moi l'intérieur", 'on dirait un *décor*', 'on est aux *States* frère !'],
        pics=[(0.0, 0.9, 793, 0.3), (0.9, 1.7, 792, 3.0), (1.7, 2.62, 786, 6.0)]),
   dict(clip=821, a=30.3, b=33.6, vo=True, caps=['Un style *fast-food*', '*nouvelle génération*'],
        pics=[(30.3, 31.9, 787, 1.0), (31.9, 33.6, 794, 1.5)]),
   dict(clip=821, a=52.6, b=55.1, vo=True, caps=['tout aussi homogène', "à l'*ancienne génération*"],
        pics=[(52.6, 53.8, 790, 1.5), (53.8, 55.1, 789, 4.0)]),
   dict(clip=812, a=15.35, b=19.65, vo=True, caps=['Regardez-moi cette *plaine de jeux*', 'elle est *immense*', 'il y a moyen de faire', "de tout et de *n'importe quoi*"],
        pics=[(15.35, 16.6, 795, 1.5), (16.6, 18.2, 797, 3.3), (18.2, 19.65, 802, 0.0)]),
   dict(clip=812, a=20.0, b=24.4, vo=True, caps=["Ici je peux m'entraîner", 'à la *boxe*', "ici je peux m'entraîner", 'à la *gymnastique*', 'ici je peux faire', 'des *roulés-boulés*'],
        pics=[(20.0, 21.05, 799, 0.4), (21.05, 22.95, 800, 0.6), (22.95, 24.4, 801, 4.5)]),
   dict(clip=812, a=25.05, b=27.95, vo=True, caps=['Et là, vous voyez', "ça c'est le *toboggan de la mort* !"], pics=[(25.05, 27.95, 803, 0.0)]),
   dict(clip=773, a=0.0, b=7.9, gate=18, gap=35, tail=20, head=8,
        caps=[(0.0, '*1999* !'), 'Tonton Chami a ouvert ses portes', 'sur *Bruxelles*', 'les premiers *fast-food halal*', 'dans tout *Bruxelles*, les *kheys* !'],
        pics=[(('c', 2), ('c', 3), 793, 0.3), (('c', 3), ('c', 4), 794, 0.5)]),   # no food under the captions
  ],
  tags=[(6, 5.0, 7.9, '1<sup style="font-size:.6em">ER</sup> FAST-FOOD HALAL')],
  tail=(791, 0.3), end=END1),
}
