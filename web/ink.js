let eraserMode = false;

function attachInkCanvas(canvas, strokes, save, signal) {
  const context = canvas.getContext("2d");
  let activeStroke = null;
  let erasingPointerId = null;
  let sized = false;

  function draw() {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    context.clearRect(0, 0, rect.width, rect.height);
    context.lineCap = 'round';
    context.lineJoin = 'round';
    context.lineWidth = 2.4;
    context.strokeStyle = '#27372c';
    context.fillStyle = '#27372c';
    for (const stroke of strokes) drawPoints(stroke.points, rect);
  }

  function drawPoints(points, rect = canvas.getBoundingClientRect()) {
    context.lineCap = 'round';
    context.lineJoin = 'round';
    context.lineWidth = 2.4;
    context.strokeStyle = '#27372c';
    context.fillStyle = '#27372c';
    if (points.length && points.every(p => p.x === points[0].x && p.y === points[0].y)) {
      context.beginPath();
      context.arc(points[0].x * rect.width, points[0].y * rect.height, 1.2, 0, Math.PI * 2);
      context.fill();
      return;
    }
    context.beginPath();
    context.moveTo(points[0].x * rect.width, points[0].y * rect.height);
    for (let i = 1; i < points.length; i++) context.lineTo(points[i].x * rect.width, points[i].y * rect.height);
    context.stroke();
  }

  function distanceToSegment(px, py, ax, ay, bx, by) {
    const dx = bx - ax;
    const dy = by - ay;
    const lengthSquared = dx * dx + dy * dy;
    const t = lengthSquared ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / lengthSquared)) : 0;
    return Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
  }

  function eraseAt(event) {
    const rect = canvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    const radius = 13;
    const removed = strokes.filter(stroke => stroke.points.some((point, index, points) => {
      const px = point.x * rect.width;
      const py = point.y * rect.height;
      return index === 0
        ? Math.hypot(x - px, y - py) <= radius
        : distanceToSegment(x, y, points[index - 1].x * rect.width, points[index - 1].y * rect.height, px, py) <= radius;
    }));
    if (!removed.length) return;
    for (const stroke of removed) strokes.splice(strokes.indexOf(stroke), 1);
    draw();
    save();
  }

  function resizeCanvas() {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const pixelRatio = Math.min(window.devicePixelRatio || 1, 3);
    const width = Math.round(rect.width * pixelRatio);
    const height = Math.round(rect.height * pixelRatio);
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    } else if (sized) {
      return;
    }
    sized = true;
    context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    draw();
  }

  function toPoint(event, rect) {
    const point = {
      x: Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width)),
      y: Math.max(0, Math.min(1, (event.clientY - rect.top) / rect.height)),
      time: Math.max(0, event.timeStamp),
      pressure: Number.isFinite(event.pressure) ? event.pressure : 0.5,
      tiltX: Number.isFinite(event.tiltX) ? event.tiltX : 0,
      tiltY: Number.isFinite(event.tiltY) ? event.tiltY : 0,
    };
    return point;
  }

  function finishStroke() {
    if (!activeStroke) return;
    activeStroke = null;
    save();
  }

  // On iPad, reserve Pencil contacts for ink while Safari scrolls ordinary finger drags.
  function suppressDrawingGesture(event) {
    if (eraserMode || activeStroke?.pointerType === 'pen' ||
        Array.from(event.changedTouches).some(touch => touch.touchType === 'stylus')) {
      if (event.cancelable) event.preventDefault();
    }
  }
  canvas.addEventListener('touchstart', suppressDrawingGesture, { passive: false, signal });
  canvas.addEventListener('touchmove', suppressDrawingGesture, { passive: false, signal });
  canvas.addEventListener('pointerdown', event => {
    if (event.pointerType === 'touch' && (!eraserMode || activeStroke)) return;
    if (event.pointerType !== 'pen' && !event.isPrimary) return;
    event.preventDefault();
    // Recover immediately if Safari omitted the previous pen's pointerup.
    if (activeStroke) finishStroke();
    if (eraserMode) {
      erasingPointerId = event.pointerId;
      eraseAt(event);
      return;
    }
    activeStroke = { pointerId: event.pointerId, pointerType: event.pointerType, points: [] };
    resizeCanvas();
    const rect = canvas.getBoundingClientRect();
    activeStroke.points.push(toPoint(event, rect));
    strokes.push(activeStroke);
    drawPoints(activeStroke.points, rect);
  }, { signal });
  function appendPoints(event) {
    const rect = canvas.getBoundingClientRect();
    const coalesced = event.getCoalescedEvents?.();
    const samples = coalesced?.length ? coalesced : [event];
    const segment = [activeStroke.points.at(-1)];
    for (const sample of samples) {
      const point = toPoint(sample, rect);
      const previous = activeStroke.points.at(-1);
      if (!previous || ['x', 'y', 'time', 'pressure', 'tiltX', 'tiltY'].some(key => previous[key] !== point[key])) {
        activeStroke.points.push(point);
        segment.push(point);
      }
    }
    if (segment.length > 1) drawPoints(segment, rect);
  }
  window.addEventListener('pointermove', event => {
    if (erasingPointerId === event.pointerId) {
      if (eraserMode) eraseAt(event);
    } else if (activeStroke?.pointerId === event.pointerId) {
      appendPoints(event);
    }
  }, { signal });
  function endPointer(event) {
    if (activeStroke?.pointerId === event.pointerId) {
      if (event.type === 'pointerup') appendPoints(event);
      finishStroke();
    }
    if (erasingPointerId === event.pointerId) erasingPointerId = null;
  }
  window.addEventListener('pointerup', endPointer, { signal });
  window.addEventListener('pointercancel', endPointer, { signal });
  resizeCanvas();
  const observer = new ResizeObserver(resizeCanvas);
  observer.observe(canvas);
  signal.addEventListener('abort', () => {
    observer.disconnect();
  }, { once: true });
}
