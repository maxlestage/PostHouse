// Le navigateur refuse tout dépôt tant que `dragover` n'est pas annulé, ce que
// les îlots de FACILE ne font pas. L'ordre des blocs reste calculé par l'îlot.
const zone = (e) => e.target instanceof Element && e.target.closest("[data-depot]");
let interne = false;

document.addEventListener("dragstart", (e) => {
  interne = Boolean(zone(e) && e.target.closest(".poignee"));
  // Firefox ne commence un glisser que s'il transporte une donnée.
  if (interne && e.dataTransfer) e.dataTransfer.setData("text/plain", "");
});
document.addEventListener("dragend", () => {
  interne = false;
});
for (const nom of ["dragover", "drop"]) {
  document.addEventListener(nom, (e) => {
    if (interne && zone(e)) e.preventDefault();
  });
}
