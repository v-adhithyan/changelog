(function () {
  const template = document.getElementById('rich-text-template');
  if (!template) return;

  document.querySelectorAll('textarea[data-rich-text]').forEach(function (field) {
    const editor = template.content.firstElementChild.cloneNode(true);
    const surface = editor.querySelector('.rich-text-surface');
    const toolbar = editor.querySelector('.rich-text-toolbar');
    const status = editor.querySelector('.rich-text-status');
    const dialog = editor.querySelector('dialog');
    const dialogStatus = dialog.querySelector('.rich-text-dialog-status');
    const insertButton = dialog.querySelector('[data-dialog=insert]');
    const blockStyle = toolbar.querySelector('select');
    const input = name => dialog.querySelector('[data-input=' + name + ']');
    const label = field.labels[0];
    const required = field.required;
    let savedRange;
    let dialogAction;
    let upload;

    status.id = field.id + '-editor-status';
    if (label) {
      label.id = field.id + '-editor-label';
      surface.setAttribute('aria-labelledby', label.id);
      label.addEventListener('click', function (event) {
        event.preventDefault();
        surface.focus();
      });
    }
    if (required) surface.setAttribute('aria-required', 'true');
    const descriptions = [field.getAttribute('aria-describedby'), status.id].filter(Boolean);
    surface.setAttribute('aria-describedby', descriptions.join(' '));

    // Django renders the initial value through the rich-text sanitizer.
    surface.innerHTML = field.value;
    field.after(editor);
    field.required = false;
    field.hidden = true;

    function sync() {
      field.value = surface.innerHTML;
      status.textContent = '';
      surface.removeAttribute('aria-invalid');
    }

    function updateSelection() {
      const selection = window.getSelection();
      if (!selection.rangeCount || !surface.contains(selection.getRangeAt(0).commonAncestorContainer)) return;
      savedRange = selection.getRangeAt(0).cloneRange();
      toolbar.querySelectorAll('[aria-pressed]').forEach(function (button) {
        button.setAttribute('aria-pressed', String(document.queryCommandState(button.dataset.command)));
      });
      const block = document.queryCommandValue('formatBlock').toLowerCase();
      blockStyle.value = Array.from(blockStyle.options).some(option => option.value === block) ? block : 'p';
    }

    function restoreSelection() {
      surface.focus();
      const range = savedRange && surface.contains(savedRange.commonAncestorContainer)
        ? savedRange
        : document.createRange();
      if (range !== savedRange) {
        range.selectNodeContents(surface);
        range.collapse(false);
      }
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
    }

    // Native editing commands keep typing and toolbar actions in a shared undo history.
    function command(name, value) {
      restoreSelection();
      document.execCommand(name, false, value);
      sync();
      updateSelection();
    }

    document.addEventListener('selectionchange', updateSelection);
    surface.addEventListener('input', sync);
    surface.addEventListener('paste', function (event) {
      event.preventDefault();
      command('insertText', event.clipboardData.getData('text/plain'));
    });
    surface.addEventListener('drop', event => event.preventDefault());
    toolbar.addEventListener('mousedown', function (event) {
      if (event.target.closest('button')) event.preventDefault();
    });
    toolbar.addEventListener('change', function () {
      command('formatBlock', blockStyle.value);
    });
    toolbar.addEventListener('click', function (event) {
      const button = event.target.closest('button');
      if (!button) return;

      if (button.dataset.command) {
        command(button.dataset.command);
        return;
      }

      if (button.dataset.action === 'code') {
        const text = savedRange && savedRange.toString();
        if (!text) {
          status.textContent = 'Select the text you want to format as inline code.';
          return;
        }
        const code = document.createElement('code');
        code.textContent = text;
        command('insertHTML', code.outerHTML);
        return;
      }

      dialogAction = button.dataset.action;
      dialog.querySelectorAll('[data-fields]').forEach(function (group) {
        group.hidden = group.dataset.fields !== dialogAction;
      });
      dialog.querySelectorAll('input').forEach(control => { control.value = ''; });
      if (dialogAction === 'link' && savedRange) input('link_text').value = savedRange.toString();
      dialogStatus.textContent = '';
      dialog.showModal();
    });

    dialog.querySelector('[data-dialog=cancel]').addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', function () {
      if (upload) upload.abort();
      insertButton.disabled = false;
      restoreSelection();
    });
    dialog.addEventListener('keydown', function (event) {
      if (event.key === 'Enter' && event.target.matches('input[type=text]')) {
        event.preventDefault();
        insertButton.click();
      }
    });

    function insert(node) {
      dialog.close();
      command('insertHTML', node.outerHTML);
    }

    insertButton.addEventListener('click', async function () {
      if (dialogAction === 'link') {
        const address = input('link_url').value.trim();
        try {
          if (!address || !['https:', 'http:', 'mailto:', 'tel:'].includes(new URL(address, document.baseURI).protocol)) {
            throw new Error('Invalid link');
          }
        } catch (error) {
          dialogStatus.textContent = 'Enter a valid link address.';
          input('link_url').focus();
          return;
        }
        const link = document.createElement('a');
        link.setAttribute('href', address);
        link.textContent = input('link_text').value.trim() || address;
        insert(link);
        return;
      }

      const file = input('image_file').files[0];
      if (!file) {
        dialogStatus.textContent = 'Choose an image to upload.';
        return;
      }
      const controller = new AbortController();
      upload = controller;
      const data = new FormData();
      data.append('file', file);
      insertButton.disabled = true;
      dialogStatus.textContent = 'Uploading image…';
      try {
        const response = await fetch(template.dataset.uploadUrl, {
          method: 'POST',
          body: data,
          headers: { 'X-CSRFToken': field.form.elements.csrfmiddlewaretoken.value },
          signal: controller.signal
        });
        if (!response.ok) throw new Error('Upload failed');
        const result = await response.json();
        if (!result.location || !['https:', 'http:'].includes(new URL(result.location, document.baseURI).protocol)) {
          throw new Error('Invalid image location');
        }
        const image = document.createElement('img');
        image.setAttribute('src', result.location);
        image.alt = input('image_alt').value.trim();
        if (!controller.signal.aborted) insert(image);
      } catch (error) {
        if (!controller.signal.aborted) {
          dialogStatus.textContent = 'Couldn’t upload this image. Check the file and try again.';
        }
      } finally {
        if (upload === controller) {
          upload = null;
          insertButton.disabled = false;
        }
      }
    });

    field.form.addEventListener('submit', function (event) {
      sync();
      if (required && !surface.textContent.trim() && !surface.querySelector('img[src]')) {
        event.preventDefault();
        surface.setAttribute('aria-invalid', 'true');
        status.textContent = 'Enter some content for this update.';
        surface.focus();
      }
    });

    field.form.addEventListener('reset', function () {
      setTimeout(function () {
        surface.innerHTML = field.value;
        savedRange = null;
        sync();
      }, 0);
    });
  });
})();
