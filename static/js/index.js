// Image comparison sliders: a range input drives the clip of the upper image.
document.querySelectorAll('.compare').forEach(function (box) {
  var range = box.querySelector('input[type=range]');
  function set() { box.style.setProperty('--pos', range.value + '%'); }
  range.addEventListener('input', set);
  set();
});

// 3D view: the buttons swap the model and keep the camera.
document.querySelectorAll('.viewer').forEach(function (viewer) {
  var model = viewer.querySelector('model-viewer');
  viewer.querySelectorAll('button[data-src]').forEach(function (button) {
    button.addEventListener('click', function () {
      model.src = button.dataset.src;
      viewer.querySelectorAll('button[data-src]').forEach(function (other) {
        var on = other === button;
        other.classList.toggle('is-active', on);
        other.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    });
  });
});
