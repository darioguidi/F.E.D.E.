#pragma once
// Frasi mostrate sullo schermo. Niente lettere accentate: il font base non le ha (usa e', piu').
// Max ~50 caratteri ciascuna (2 righe da 26).

const char *FRASI_DOLCI[] = {
  "Ciao Fede, sei bellissima!",
  "Ti voglio bene!",
  "Fai una pausa, te la meriti",
  "Bevi un po' d'acqua!",
  "Sei la mia umana preferita",
  "Ce la fai, io sono qui",
  "Un abbraccio virtuale per te",
  "Oggi brilli piu' del mio schermo",
};

const char *FRASI_SCOSSO[] = {
  "Ehi! Mi gira la testa!",
  "Piano, piano!",
  "Non sono un frullatore!",
  "Che terremoto!",
};

const char *FRASI_SALUTO[] = {
  "Ciao Fede! Mi mancavi",
  "Eccoti! Bentornata",
  "Buongiorno raggio di sole",
};

const char *FRASI_SOLLEVATO[] = {
  "Mettimi giu'!",
  "Soffro di vertigini!",
};

#define NUM(lista)   (sizeof(lista) / sizeof(lista[0]))
#define FRASE(lista) lista[random(NUM(lista))]
