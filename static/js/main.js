// Optional: show file name on upload
document.addEventListener('DOMContentLoaded', function () {
  const fileInput = document.querySelector('input[type="file"]');
  if (fileInput) {
    fileInput.addEventListener('change', function () {
      const label = document.createElement('small');
      label.textContent = `Selected: ${fileInput.files[0].name}`;
      fileInput.parentNode.appendChild(label);
    });
  }
});