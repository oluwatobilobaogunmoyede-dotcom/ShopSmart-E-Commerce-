document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('form').forEach((form) => {
    form.addEventListener('submit', () => {
      const button = form.querySelector('button[type="submit"], button:not([type])');
      if (button && !button.disabled && form.checkValidity()) {
        button.dataset.originalText = button.textContent;
        if (button.textContent.trim().toLowerCase().includes('add to cart')) button.textContent = 'Adding...';
      }
    });
  });
});
