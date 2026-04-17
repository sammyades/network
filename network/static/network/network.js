document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.like-btn').forEach(button => {
        button.onclick = function() {
            const postId = this.dataset.id;
            fetch(`/like/${postId}`, {
                method: 'POST',
                headers: {
                    "X-CSRFToken": getCookie("csrftoken") 
                }
            })
            .then(response => response.json())
            .then(data => {
                
                document.querySelector(`#like-count-${postId}`).innerHTML = data.likes_count;
                
            });
        };
    });
});

async function toggleLike(button) {
    const postId = button.getAttribute('data-id');
    const icon = button.querySelector('i');
    const countSpan = document.querySelector(`#likes-count-${postId}`);

    try {
        const response = await fetch(`/like/${postId}`, {
            method: 'PUT',
            headers: {
                // REQUIRED: Fetch CSRF token for Django safety
                'X-CSRFToken': getCookie('csrftoken'),
                'Content-Type': 'application/json'
            }
        });

        const data = await response.json();

        if (response.ok) {
            // Update the count
            countSpan.innerText = data.like_count;

            // Toggle icon appearance
            if (data.liked) {
                icon.classList.remove('far'); // Empty heart
                icon.classList.add('fas');    // Solid heart
                button.classList.add('liked');
            } else {
                icon.classList.remove('fas');
                icon.classList.add('far');
                button.classList.remove('liked');
            }
        }
    } catch (error) {
        console.error("Error toggling like:", error);
    }
}


function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


async function likePost(postId) {
    const response = await fetch(`/like/${postId}`, {
        method: 'PUT',
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    });

    const data = await response.json();

    if (response.ok) {
        const btn = document.querySelector(`#like-btn-${postId}`);
        const count = document.querySelector(`#like-count-${postId}`);
        
        // Update count
        count.innerText = data.like_count;

        // Toggle heart icon appearance
        if (data.liked) {
            btn.innerHTML = '<i class="fas fa-heart" style="color: red;"></i>';
        } else {
            btn.innerHTML = '<i class="far fa-heart"></i>';
        }
    }
}



function showEditForm(postId) {
    console.log("Edit button clicked for post ID:", postId); 

    const contentDiv = document.querySelector(`#content-${postId}`);
    if (!contentDiv) {
        console.error("Could not find content div for ID:", postId);
        return;
    }
    const originalContent = contentDiv.innerText;

    // Replace content with a textarea and a Save button
    contentDiv.innerHTML = `
        <textarea id="textarea-${postId}" class="form-control mb-2">${originalContent}</textarea>
        <button class="btn btn-primary btn-sm" onclick="saveEdit('${postId}')">Save</button>
        <button class="btn btn-secondary btn-sm" onclick="cancelEdit('${postId}', '${originalContent}')">Cancel</button>
    `;
}

async function saveEdit(postId) {
    const newContent = document.querySelector(`#textarea-${postId}`).value;

    const response = await fetch(`/edit/${postId}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            content: newContent
        })
    });

    const data = await response.json();

    if (response.ok) {
        // Update the div with the new content returned from the server
        document.querySelector(`#content-${postId}`).innerText = data.content;
    } else {
        alert(data.error);
    }
}

function cancelEdit(postId, originalContent) {
    document.querySelector(`#content-${postId}`).innerText = originalContent;
}


document.querySelector('#new-post-form').onsubmit = function(e) {
    e.preventDefault(); // Prevent standard form submission

    const content = document.querySelector('#post-content').value;
    const csrftoken = getCookie('csrftoken'); // Use your existing helper

    fetch('/create', {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrftoken,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ content: content })
    })
    .then(response => response.json())
    .then(result => {
        // Logically prepend the new post to your post list via JavaScript
        console.log("Post created!", result);
        location.reload(); // Quickest way to see the new post with full styling
    });
};


function toggle_follow(userId) {
    fetch(`/follow/${userId}`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(result => {
        // Update follower count on the profile page
        document.querySelector('#follower-count').innerHTML = result.followers_count;
        
        // Toggle button text between "Follow" and "Unfollow"
        const followBtn = document.querySelector('#follow-btn');
        followBtn.innerText = result.is_following ? "Unfollow" : "Follow";
    });
}



