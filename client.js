// Crée une connexion WebSocket avec le serveur via SocketIO
var socket = io.connect('http://' + window.location.hostname + ':' + window.location.port);

// Fonction pour envoyer un message au serveur
function envoyerMot(mot) {
    socket.send(mot);  // Envoie le mot au serveur via WebSocket
}

// Écoute les messages du serveur
socket.on('message', function(msg) {
    console.log("Message du serveur :", msg);  // Affiche le message reçu dans la console

    // Affiche le message dans la page HTML
    const messagesDiv = document.getElementById("messages");
    const messageElement = document.createElement("p");
    messageElement.textContent = msg;
    messagesDiv.appendChild(messageElement);
});

// Fonction pour gérer l'envoi du message au serveur à partir de l'input
function envoyer() {
    const mot = document.getElementById("mot").value;  // Récupère le mot de l'input
    if (mot) {
        envoyerMot(mot);  // Envoie le mot au serveur
        document.getElementById("mot").value = "";  // Réinitialise le champ de texte
    }
}
socket.on('Debutjeu', function(data) {
    console.log(data.message);  // Affiche le message
    console.log(data.lettres);  // Affiche la liste des lettres
});


// Écoute le bouton pour envoyer un message
document.getElementById("envoyer").addEventListener("click", envoyer);




