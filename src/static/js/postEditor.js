const postBody = document.getElementById("postBody");
const postPreview = document.getElementById("postPreview");
const postUploads = document.getElementById("postUploads");
const insertPostImage = document.getElementById("insertPostImage");
const postEditorError = document.getElementById("postEditorError");

if (postBody) {
    const images = [];

    function renderText(text, parent) {
        const pattern = /(\*\*[^*\n]+\*\*|__[^_\n]+__|~~[^~\n]+~~|\*[^*\n]+\*)/g;
        const tags = {"**": "strong", "__": "u", "~~": "s", "*": "em"};
        text.split(pattern).forEach(part => {
            const marker = tags[part.slice(0, 2)] ? part.slice(0, 2) : part.slice(0, 1);
            if (tags[marker] && part.length > marker.length * 2 && part.endsWith(marker) && part.match(pattern)?.[0] === part) {
                const element = document.createElement(tags[marker]);
                element.textContent = part.slice(marker.length, -marker.length);
                parent.append(element);
            } else {
                parent.append(document.createTextNode(part));
            }
        });
    }

    function renderPreview() {
        postPreview.replaceChildren();
        const pattern = /\[image:([1-9][0-9]{0,2})\]/g;
        let start = 0;
        for (const match of postBody.value.matchAll(pattern)) {
            renderText(postBody.value.slice(start, match.index), postPreview);
            const item = images[Number(match[1]) - 1];
            if (item) {
                const figure = document.createElement("figure");
                const picture = document.createElement("img");
                picture.src = item.url;
                picture.alt = item.alt.value || "Selected image";
                picture.className = "post-image";
                const label = document.createElement("label");
                label.textContent = "Image description (optional)";
                label.htmlFor = item.alt.id;
                item.alt.hidden = false;
                figure.append(picture, label, item.alt);
                postPreview.append(figure);
            } else {
                postPreview.append(document.createTextNode(match[0]));
            }
            start = match.index + match[0].length;
        }
        renderText(postBody.value.slice(start), postPreview);
        images.forEach(item => {
            if (!item.alt.isConnected) postUploads.append(item.alt);
        });
    }

    document.querySelectorAll("[data-format]").forEach(button => {
        button.addEventListener("click", () => {
            const marker = button.dataset.format;
            const start = postBody.selectionStart;
            const end = postBody.selectionEnd;
            const selected = postBody.value.slice(start, end);
            if (postBody.value.length + marker.length * 2 > postBody.maxLength) return;
            postBody.setRangeText(marker + selected + marker, start, end, "end");
            postBody.focus();
            postBody.setSelectionRange(start + marker.length, end + marker.length);
            renderPreview();
        });
    });

    insertPostImage.addEventListener("click", () => {
        if (images.length >= 8) {
            postEditorError.textContent = "You can insert up to 8 images per post.";
            return;
        }
        const start = postBody.selectionStart;
        const end = postBody.selectionEnd;
        const input = document.createElement("input");
        input.type = "file";
        input.accept = "image/jpeg,image/png,image/webp";
        input.name = "pictures";
        input.addEventListener("change", () => {
            const file = input.files[0];
            if (!file) {
                input.remove();
                return;
            }
            const marker = "[image:" + (images.length + 1) + "]";
            if (file.size > 5 * 1024 * 1024 || postBody.value.length + marker.length - (end - start) > postBody.maxLength) {
                input.remove();
                postEditorError.textContent = "Choose an image under 5 MB and check the post length.";
                return;
            }
            const alt = document.createElement("input");
            alt.name = "imageAlts";
            alt.id = "postImageAlt" + (images.length + 1);
            alt.maxLength = 200;
            alt.placeholder = "Describe the image";
            postUploads.append(input, alt);
            images.push({url: URL.createObjectURL(file), alt: alt});
            postBody.setRangeText(marker, start, end, "end");
            postBody.focus();
            postEditorError.textContent = "";
            renderPreview();
        }, {once: true});
        postUploads.append(input);
        input.addEventListener("cancel", () => input.remove(), {once: true});
        input.click();
    });

    postBody.addEventListener("input", renderPreview);
    postBody.form.addEventListener("submit", () => {
        images.forEach(item => postUploads.append(item.alt));
    });
}
