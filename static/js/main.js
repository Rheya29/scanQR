const fileInput = document.getElementById("qrFile");
const dropZone = document.getElementById("dropZone");
const fileName = document.getElementById("fileName");
const analyzeBtn = document.getElementById("analyzeBtn");

if (fileInput) {

    fileInput.addEventListener("change", function () {

        if (this.files.length > 0) {

            fileName.classList.remove("hidden");

            fileName.innerHTML =
                `<i class="fa-solid fa-circle-check"></i> ${this.files[0].name}`;

        }

    });

}

["dragenter", "dragover"].forEach(event => {

    dropZone.addEventListener(event, e => {

        e.preventDefault();

        dropZone.classList.add(
            "bg-cyan-500/20",
            "border-cyan-300",
            "scale-105"
        );

    });

});

["dragleave", "drop"].forEach(event => {

    dropZone.addEventListener(event, e => {

        e.preventDefault();

        dropZone.classList.remove(
            "bg-cyan-500/20",
            "border-cyan-300",
            "scale-105"
        );

    });

});

dropZone.addEventListener("drop", e => {

    e.preventDefault();
    e.stopPropagation();

    const files = e.dataTransfer.files;

    if (!files || files.length === 0) {
        return;
    }

    const file = files[0];

    // Only allow PNG, JPG and JPEG
    const allowedTypes = [
        "image/png",
        "image/jpeg"
    ];

    if (!allowedTypes.includes(file.type)) {

        fileName.classList.remove("hidden");

        fileName.innerHTML =
            `<i class="fa-solid fa-circle-xmark"></i> Invalid file type. Please select a PNG, JPG or JPEG image.`;

        return;
    }

    // Put dropped file into the actual file input
    const dataTransfer = new DataTransfer();

    dataTransfer.items.add(file);

    fileInput.files = dataTransfer.files;

    // Show selected filename
    fileName.classList.remove("hidden");

    fileName.innerHTML =
        `<i class="fa-solid fa-circle-check"></i> ${file.name}`;

});

document
    .getElementById("uploadForm")
    .addEventListener("submit", function () {

        analyzeBtn.disabled = true;

        analyzeBtn.innerHTML =
            `<i class="fa-solid fa-spinner fa-spin"></i> Analyzing...`;

    });