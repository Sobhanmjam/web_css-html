console.log("network.js loaded")

function getCookie(name) {
    const cookies = document.cookie.split(";");
    for(let cookie of cookies) {
        cookie = cookie.trim();
        if (cookie.startsWith(name + "=")) {
            return decodeURIComponent(cookie.substring(name.length + 1));
        }
    }
    return null;
}

document.addEventListener("DOMContentLoaded", function() {
    document.querySelectorAll(".edit-button").forEach(button => {
        button.addEventListener("click", function() {
            const postId = this.dataset.id;
            if (this.dataset.editing === "true") {
                return
            }
            this.dataset.editing = "true";
            const postDiv = this .closest(".post");
            console.log(postDiv);
            const content = postDiv.querySelector("p");
            const textarea = document.createElement("textarea");
            textarea.value = content.innerText;
            content.replaceWith(textarea);
            const saveButton = document.createElement("button");
            saveButton.innerText = "save";
            postDiv.append(saveButton);
            saveButton.addEventListener("click", function() {
                const newContent = textarea.value;
                
                fetch(`/edit/${postId}`, {
                    method: "PUT",
                    headers: { "X-CSRFToken": getCookie("csrftoken")
                    },
                    body: JSON.stringify({
                        content: newContent
                    })
                })
                .then(response => response.json())
                .then(result => {
                    if (result.message) {
                        const newParagraph = document.createElement("p");
                        newParagraph.innerText = newContent;
                        textarea.replaceWith(newParagraph);
                        saveButton.remove();
                    } else{
                        console.log(result.error);
                    }
                });
            });
        });
    });
    document.querySelectorAll(".like-button").forEach(button => {
    button.addEventListener("click", function() {
        const postId = this.dataset.id;
        fetch(`/like/${postId}`, {
            method: "POST",
            headers: {
                "X-CSRFToken": getCookie("csrftoken")
            }
        })
        .then(response => response.json())
        .then(result => {
            console.log(result);
            this.innerText = result.liked ? "Unlike" : "Like";
            const postDiv = this.closest(".post");
            postDiv.querySelector(".like-count").innerText = result.likes;
        });
    });
})
});