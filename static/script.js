var socket = io();

function getCurrentTime(){

    let now = new Date();

    let hours = now.getHours();

    let minutes = now.getMinutes();

    if(minutes < 10){

        minutes = "0" + minutes;
    }

    return hours + ":" + minutes;
}

function sendMessage(){

    let input = document.getElementById("message");

    let message = input.value.trim();

    if(message !== ""){

        socket.send(message);

        input.value = "";
    }
}

socket.on('message', function(msg){

    let messages = document.getElementById("messages");

    let div = document.createElement("div");

    div.className = "message";

    div.innerHTML = `
        <p>${msg}</p>
        <span class="time">${getCurrentTime()}</span>
    `;

    messages.appendChild(div);

    messages.scrollTop = messages.scrollHeight;
});

document.getElementById("message")
.addEventListener("keypress", function(event){

    if(event.key === "Enter"){

        sendMessage();
    }
});

let typingTimeout;

document.getElementById("message")
.addEventListener("input", function(){

    socket.emit("typing");

    clearTimeout(typingTimeout);

    typingTimeout = setTimeout(() => {

        document.getElementById(
            "typing-status"
        ).innerHTML = "";

    }, 1000);
});

socket.on("typing", function(data){

    document.getElementById(
        "typing-status"
    ).innerHTML = data;
});

socket.on('online_users', function(users){

    document.getElementById(
        "online-users"
    ).innerHTML =
    "🟢 Online Users: " + users.join(", ");
});

let darkMode = true;

function toggleTheme(){

    if(darkMode){

        document.body.classList.add("light-mode");

        darkMode = false;

    }else{

        document.body.classList.remove("light-mode");

        darkMode = true;
    }
}

function addEmoji(emoji){

    let input = document.getElementById(
        "message"
    );

    input.value += emoji;
}