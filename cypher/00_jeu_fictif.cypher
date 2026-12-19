// Jeu fictif : fournisseurs, sites, produits et dépendances. Aucune donnée réelle.
UNWIND [
  {id:'F1',nom:'Fournisseur Alpha'},{id:'F2',nom:'Fournisseur Beta'},{id:'F3',nom:'Fournisseur Gamma'},
  {id:'S1',nom:'Entrepot Nord'},{id:'S2',nom:'Entrepot Sud'},{id:'P1',nom:'Produit Phare'},{id:'P2',nom:'Produit Saison'}
] AS e MERGE (n:Entite {id:e.id}) SET n.nom = e.nom;
UNWIND [['P1','S1'],['P1','S2'],['P2','S1'],['S1','F1'],['S2','F1'],['S2','F2'],['F1','F3']] AS d
MATCH (a:Entite {id:d[0]}),(b:Entite {id:d[1]}) MERGE (a)-[:DEPEND_DE]->(b);
