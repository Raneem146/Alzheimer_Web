const themeToggle = document.getElementById("themeToggle");

const savedTheme = localStorage.getItem("cerevia-theme");

if (savedTheme === "dark") {
    document.body.classList.add("dark");
}

function updateThemeButton() {
    const isDark = document.body.classList.contains("dark");

    themeToggle.textContent = isDark
        ? "☀ Light Mode"
        : "☾ Dark Mode";
}

updateThemeButton();

themeToggle.addEventListener("click", () => {

    document.body.classList.toggle("dark");

    const isDark = document.body.classList.contains("dark");

    localStorage.setItem(
        "cerevia-theme",
        isDark ? "dark" : "light"
    );

    updateThemeButton();

});
// MRI Image Upload

const imageInput = document.getElementById("imageInput");
const dropZone = document.getElementById("dropZone");
const imagePreview = document.getElementById("imagePreview");
const previewPlaceholder = document.getElementById("previewPlaceholder");
const analyzeBtn = document.getElementById("analyzeBtn");
const fileName = document.getElementById("fileName");

let previewURL = null;

if (imageInput && dropZone) {

    function showPreview(file) {

        if (!file) return;

        if (!["image/jpeg", "image/png"].includes(file.type)) {
            alert("Please select a JPG or PNG image.");
            imageInput.value = "";
            analyzeBtn.disabled = true;
            imagePreview.hidden = true;
            previewPlaceholder.hidden = false;
            fileName.textContent = "";
            return;
        }

        analyzeBtn.disabled = true;

        if (previewURL) {
            URL.revokeObjectURL(previewURL);
        }

        previewURL = URL.createObjectURL(file);

        imagePreview.onload = function () {
            imagePreview.hidden = false;
            previewPlaceholder.hidden = true;
            fileName.textContent = file.name;
            analyzeBtn.disabled = false;
        };

        imagePreview.onerror = function () {
            alert("Unable to read this image.");
            imageInput.value = "";
            imagePreview.hidden = true;
            previewPlaceholder.hidden = false;
            analyzeBtn.disabled = true;
            fileName.textContent = "";
        };

        imagePreview.src = previewURL;
    }

    imageInput.addEventListener("change", function () {
        showPreview(this.files[0]);
    });

    dropZone.addEventListener("dragover", function (event) {
        event.preventDefault();
        dropZone.classList.add("dragover");
    });

    dropZone.addEventListener("dragleave", function () {
        dropZone.classList.remove("dragover");
    });

    dropZone.addEventListener("drop", function (event) {
        event.preventDefault();
        dropZone.classList.remove("dragover");

        const file = event.dataTransfer.files[0];

        if (file) {
            const transfer = new DataTransfer();
            transfer.items.add(file);
            imageInput.files = transfer.files;
            showPreview(file);
        }
    });

}
