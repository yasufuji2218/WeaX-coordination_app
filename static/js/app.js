const fileInput = document.getElementById("imageUpload");
const dropZone = document.getElementById("dropZone");
const previewWrap = document.getElementById("previewWrap");
const imagePreview = document.getElementById("imagePreview");
const clearButton = document.getElementById("clearButton");
const analyzeButton = document.getElementById("analyzeButton");
const generateImages = document.getElementById("generateImages");
const statusText = document.getElementById("statusText");
const statusDot = document.getElementById("statusDot");
const progress = document.getElementById("progress");
const resultSection = document.getElementById("resultSection");
const itemGrid = document.getElementById("itemGrid");
const jsonOutput = document.getElementById("jsonOutput");
const jsonToggle = document.getElementById("jsonToggle");
const generatedSection = document.getElementById("generatedSection");
const generatedGrid = document.getElementById("generatedGrid");
const generationErrors = document.getElementById("generationErrors");
const maxUploadBytes = 10 * 1024 * 1024;
const allowedImageTypes = new Set(["image/jpeg", "image/png", "image/webp"]);
let previewUrl = null;

const itemLabels = {
    upper_body_clothing: "上半身の衣類",
    lower_body_clothing: "下半身の衣類",
    footwear: "履物",
    accessories: "アクセサリー",
    bags: "バッグ",
};

function setStatus(message, state = "idle") {
    statusText.textContent = message;
    statusDot.className = `status-dot ${state === "idle" ? "" : state}`;
    progress.hidden = state !== "running";
}

function setSelectedFile(file) {
    if (!file) return;
    if (!allowedImageTypes.has(file.type)) {
        setStatus("JPEG、PNG、WebP形式の画像を選択してください。", "error");
        return;
    }
    if (file.size === 0) {
        setStatus("画像ファイルが空です。", "error");
        return;
    }
    if (file.size > maxUploadBytes) {
        setStatus("画像サイズは10MB以下にしてください。", "error");
        return;
    }

    const dataTransfer = new DataTransfer();
    dataTransfer.items.add(file);
    fileInput.files = dataTransfer.files;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = URL.createObjectURL(file);
    imagePreview.src = previewUrl;
    previewWrap.hidden = false;
    dropZone.hidden = true;
    setStatus("画像を確認し、分析を開始してください。");
}

fileInput.addEventListener("change", () => setSelectedFile(fileInput.files[0]));
clearButton.addEventListener("click", () => {
    fileInput.value = "";
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = null;
    imagePreview.removeAttribute("src");
    previewWrap.hidden = true;
    dropZone.hidden = false;
    resultSection.hidden = true;
    generatedSection.hidden = true;
    setStatus("画像を選択してください。");
});

["dragenter", "dragover"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.add("dragging");
    });
});
["dragleave", "drop"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.remove("dragging");
    });
});
dropZone.addEventListener("drop", (event) => setSelectedFile(event.dataTransfer.files[0]));

function renderDetails(details) {
    itemGrid.replaceChildren();
    Object.entries(itemLabels).forEach(([key, label]) => {
        const card = document.createElement("article");
        const value = details[key] || "なし";
        card.className = `item-card${value === "なし" ? " empty" : ""}`;
        const heading = document.createElement("h3");
        heading.textContent = label;
        const paragraph = document.createElement("p");
        paragraph.textContent = value;
        card.append(heading, paragraph);
        itemGrid.appendChild(card);
    });
    jsonOutput.textContent = JSON.stringify(details, null, 2);
    resultSection.hidden = false;
}

function renderGeneratedImages(images, errors) {
    generatedGrid.replaceChildren();
    Object.entries(images || {}).forEach(([key, image]) => {
        const card = document.createElement("article");
        card.className = "image-card";
        const img = document.createElement("img");
        img.src = `data:${image.mime_type};base64,${image.data}`;
        img.alt = `${itemLabels[key] || key}の生成画像`;
        const heading = document.createElement("h3");
        heading.textContent = itemLabels[key] || key;
        card.append(img, heading);
        generatedGrid.appendChild(card);
    });

    const errorEntries = Object.entries(errors || {});
    generationErrors.hidden = errorEntries.length === 0;
    generationErrors.textContent = errorEntries.length
        ? `一部の画像生成に失敗しました: ${errorEntries.map(([key]) => itemLabels[key] || key).join("、")}`
        : "";

    generatedSection.hidden = Object.keys(images || {}).length === 0 && errorEntries.length === 0;
}

analyzeButton.addEventListener("click", async () => {
    const file = fileInput.files[0];
    if (!file) {
        setStatus("画像ファイルを選択してください。", "error");
        return;
    }

    analyzeButton.disabled = true;
    resultSection.hidden = true;
    generatedSection.hidden = true;
    setStatus("AIが画像を分析しています。", "running");

    const formData = new FormData();
    formData.append("file", file);
    formData.append("generate_images", String(generateImages.checked));

    try {
        const response = await fetch("/process_image", { method: "POST", body: formData });
        const data = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(data.error || "処理に失敗しました。");

        renderDetails(data.extracted_details);
        renderGeneratedImages(data.generated_images, data.generation_errors);
        setStatus("分析が完了しました。", "success");
    } catch (error) {
        setStatus(error.message || "通信エラーが発生しました。", "error");
    } finally {
        analyzeButton.disabled = false;
    }
});

jsonToggle.addEventListener("click", () => {
    jsonOutput.hidden = !jsonOutput.hidden;
    jsonToggle.textContent = jsonOutput.hidden ? "JSONを表示" : "JSONを隠す";
});
