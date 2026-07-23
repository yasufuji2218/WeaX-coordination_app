const fileInput = document.getElementById("demoFile");
const dropZone = document.getElementById("dropZone");
const preview = document.getElementById("preview");
const previewImage = document.getElementById("previewImage");
const demoButton = document.getElementById("demoButton");
const status = document.getElementById("status");
const resultGrid = document.getElementById("resultGrid");
let previewUrl = null;

const sample = [
    ["上半身", "チャコールグレーのオーバーサイズジャケット。落ち着いた質感で、白いインナーとレイヤード。"],
    ["下半身", "黒のストレートパンツ。装飾を抑えたミニマルなシルエット。"],
    ["靴", "白を基調としたローカットスニーカー。厚みのあるソール。"],
    ["アクセサリー", "シルバー系の細身ネックレス。"],
    ["バッグ", "黒のコンパクトなショルダーバッグ。"],
];

fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];
    if (!file) return;
    if (!file.type.startsWith("image/")) {
        status.textContent = "IMAGE REQUIRED";
        fileInput.value = "";
        return;
    }
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = URL.createObjectURL(file);
    previewImage.src = previewUrl;
    preview.hidden = false;
    dropZone.hidden = true;
});

demoButton.addEventListener("click", () => {
    status.textContent = "LOADING SAMPLE";
    resultGrid.innerHTML = '<p class="empty-state">サンプル結果を構成しています...</p>';
    window.setTimeout(() => {
        resultGrid.replaceChildren();
        sample.forEach(([label, description]) => {
            const item = document.createElement("article");
            item.className = "result-item";
            const heading = document.createElement("h3");
            heading.textContent = label;
            const paragraph = document.createElement("p");
            paragraph.textContent = description;
            item.append(heading, paragraph);
            resultGrid.appendChild(item);
        });
        status.textContent = "SAMPLE READY";
    }, 550);
});
