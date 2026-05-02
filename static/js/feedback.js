document.addEventListener("DOMContentLoaded", () => {
    const feedbackForm = document.getElementById("feedbackForm");
    const feedbackMessage = document.getElementById("feedbackMessage");
    const stars = document.querySelectorAll(".star-rating i");
    const ratingInput = document.getElementById("rating");

    // Star Rating Logic
    stars.forEach((star) => {
        star.addEventListener("click", () => {
            let value = parseInt(star.getAttribute("data-value"));
            ratingInput.value = value;
            
            stars.forEach((s, idx) => {
                if (idx < value) {
                    s.classList.remove("fa-regular");
                    s.classList.add("fa-solid", "active");
                } else {
                    s.classList.remove("fa-solid", "active");
                    s.classList.add("fa-regular");
                }
            });
        });
    });

    if (feedbackForm) {
        feedbackForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            const rating = ratingInput.value;
            const comments = document.getElementById("comments").value;

            if (!rating || parseInt(rating) === 0) {
                showMessage("Please select a star rating.", "error");
                return;
            }

            if (!comments) {
                showMessage("Please provide your comments.", "error");
                return;
            }

            try {
                const response = await fetch("/feedback", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ rating: parseInt(rating), comments })
                });

                const result = await response.json();

                if (response.ok && result.status === "success") {
                    showMessage(result.msg || "Feedback submitted successfully!", "success");
                    feedbackForm.reset();
                    
                    // Reset Stars
                    ratingInput.value = "";
                    stars.forEach(s => {
                        s.classList.remove("fa-solid", "active");
                        s.classList.add("fa-regular");
                    });
                } else {
                    showMessage(result.msg || "Failed to submit feedback.", "error");
                }
            } catch (error) {
                console.error("Feedback error:", error);
                showMessage("An error occurred. Please try again later.", "error");
            }
        });
    }

    function showMessage(msg, type) {
        feedbackMessage.style.display = "block";
        feedbackMessage.textContent = msg;
        if (type === "success") {
            feedbackMessage.className = "success-msg";
        } else {
            feedbackMessage.className = "error-msg";
        }

        setTimeout(() => {
            feedbackMessage.style.display = "none";
        }, 5000);
    }
});
