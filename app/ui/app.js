const play = document.getElementById("play");
const quit = document.getElementById("quit");
play.addEventListener("click", () => {
  document.getElementById("status").textContent = "DÉMARRAGE DU MOTEUR 3D…";
  window.webkit.messageHandlers.genios.postMessage("launch");
});
quit.addEventListener("click", () => window.webkit.messageHandlers.genios.postMessage("quit"));
