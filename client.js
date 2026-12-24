window.__ModuleLoader__.load({
  id: '@local/dsh-christmas',
  factory(require) {
    const React = require('react');
    const h = React.createElement;

    const CSS = `
.dsh-xmas-layer{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:2990;}
.dsh-xmas-flake{position:absolute;top:-12px;color:#fff;line-height:1;text-shadow:0 0 6px rgba(255,255,255,.7);animation:dsh-xmas-fall linear infinite;}
@keyframes dsh-xmas-fall{0%{transform:translate3d(0,-10vh,0) rotate(0deg)}100%{transform:translate3d(var(--drift,20px),112vh,0) rotate(360deg)}}
.dsh-xmas-lights{position:fixed;left:0;right:0;top:0;height:34px;pointer-events:none;overflow:hidden;z-index:2995;}
.dsh-xmas-bulb{position:absolute;top:0;width:10px;height:10px;margin-left:-5px;border-radius:50% 50% 60% 60%;animation:dsh-xmas-twinkle 1.6s ease-in-out infinite alternate;}
@keyframes dsh-xmas-twinkle{0%{opacity:.25;box-shadow:none}100%{opacity:1;box-shadow:0 0 10px 3px currentColor}}
.dsh-xmas-card{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:3001;pointer-events:auto;padding:10px 16px;border-radius:14px;background:linear-gradient(135deg,#b71c1c,#e53935);color:#fff;font-size:14px;font-weight:700;white-space:nowrap;box-shadow:0 8px 24px rgba(183,28,28,.4);border:1px solid rgba(255,255,255,.35);animation:dsh-xmas-pop .45s cubic-bezier(.2,1.4,.4,1);}
@keyframes dsh-xmas-pop{0%{opacity:0;transform:translate(-50%,14px) scale(.85)}100%{opacity:1;transform:translate(-50%,0) scale(1)}}
.dsh-xmas-santa{position:fixed;right:14px;top:44px;z-index:3002;width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.4);background:linear-gradient(135deg,#e53935,#b71c1c);color:#fff;font-size:20px;line-height:1;display:grid;place-items:center;cursor:pointer;pointer-events:auto;box-shadow:0 6px 16px rgba(183,28,28,.45);transition:transform .15s ease;}
.dsh-xmas-santa:hover{transform:scale(1.1) rotate(-6deg);}
.dsh-xmas-hat{position:fixed;z-index:3003;width:74px;height:62px;pointer-events:none;filter:drop-shadow(0 3px 5px rgba(0,0,0,.35));animation:dsh-xmas-sway 2.8s ease-in-out infinite;transform-origin:70% 90%;}
@keyframes dsh-xmas-sway{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(5deg)}}
@media (prefers-reduced-motion: reduce){.dsh-xmas-flake,.dsh-xmas-hat{animation:none;}.dsh-xmas-flake{display:none;}}
`;

    const COLORS = ['#e53935', '#ffd23f', '#2e7d32', '#42a5f5', '#ff7043', '#ffffff'];
    const WISHES = [
      '🎄 圣诞快乐！',
      '🎅 圣诞老人来啦～',
      '⛄ 堆个雪人陪我玩',
      '🔔 叮叮当，叮叮当',
      '🍬 给你一颗糖',
      '⭐ 今年的愿望实现了吗？',
    ];

    function Snow() {
      const flakes = React.useMemo(() => {
        const out = [];
        for (let i = 0; i < 42; i++) {
          out.push({
            left: Math.random() * 100,
            size: 4 + Math.random() * 9,
            dur: 7 + Math.random() * 10,
            delay: -Math.random() * 16,
            drift: (Math.random() * 2 - 1) * 90,
            opacity: 0.45 + Math.random() * 0.5,
            glyph: Math.random() < 0.2 ? '❄' : '●',
          });
        }
        return out;
      }, []);
      return h('div', { className: 'dsh-xmas-layer', 'aria-hidden': true },
        flakes.map((f, i) => h('span', {
          key: i,
          className: 'dsh-xmas-flake',
          style: {
            left: f.left + 'vw',
            fontSize: f.size + 'px',
            opacity: f.opacity,
            animationDuration: f.dur + 's',
            animationDelay: f.delay + 's',
            '--drift': f.drift + 'px',
          },
        }, f.glyph)),
      );
    }

    function Lights() {
      const bulbs = React.useMemo(() => {
        const out = [];
        for (let i = 0; i < 36; i++) {
          out.push({
            left: (i + 0.5) * 100 / 36,
            color: COLORS[i % COLORS.length],
            delay: (i % 7) * 0.22,
            top: 2 + Math.abs(Math.sin(i * 0.55)) * 16,
          });
        }
        return out;
      }, []);
      return h('div', { className: 'dsh-xmas-lights', 'aria-hidden': true },
        bulbs.map((b, i) => h('span', {
          key: i,
          className: 'dsh-xmas-bulb',
          style: {
            left: b.left + 'vw',
            top: b.top + 'px',
            background: b.color,
            color: b.color,
            animationDelay: b.delay + 's',
          },
        })),
      );
    }

    function SantaHat() {
      const ref = React.useRef(null);
      React.useEffect(() => {
        let raf = 0;
        function place() {
          const el = ref.current;
          if (!el) return;
          const root = document.querySelector('.dsh-pet-root') || document.querySelector('.dsh-pet-mini');
          if (root) {
            const r = root.getBoundingClientRect();
            const w = el.offsetWidth || 74, hgt = el.offsetHeight || 62;
            if (r.width > 0 && r.height > 0) {
              // sit on top-left third of the whale, tilted
              el.style.left = Math.max(4, Math.min(window.innerWidth - w - 4, r.left + r.width * 0.22 - w * 0.35)) + 'px';
              el.style.top = (r.top - hgt * 0.62) + 'px';
              el.style.display = '';
            } else {
              el.style.display = 'none';
            }
          } else {
            el.style.display = 'none';
          }
          raf = requestAnimationFrame(place);
        }
        place();
        return () => cancelAnimationFrame(raf);
      }, []);
      return h('svg', { ref, className: 'dsh-xmas-hat', viewBox: '0 0 80 66', 'aria-hidden': true },
        h('path', { d: 'M8 58 C12 30 36 6 70 8 C60 18 56 30 56 46 L52 58 Z', fill: '#d32f2f' }),
        h('path', { d: 'M50 46 C56 36 62 24 70 8 C60 18 56 30 56 46 Z', fill: '#b71c1c' }),
        h('rect', { x: 4, y: 50, width: 60, height: 12, rx: 6, fill: '#ffffff' }),
        h('circle', { cx: 72, cy: 10, r: 9, fill: '#ffffff' }),
      );
    }

    function Christmas() {
      const [wish, setWish] = React.useState(null);
      const [snow, setSnow] = React.useState(true);
      const timer = React.useRef(null);
      React.useEffect(() => () => clearTimeout(timer.current), []);
      function onClick() {
        if (!snow) { setSnow(true); return; }
        setWish(WISHES[Math.floor(Math.random() * WISHES.length)]);
        clearTimeout(timer.current);
        timer.current = setTimeout(() => setWish(null), 2600);
      }
      return h(React.Fragment, null,
        snow ? h(Snow, null) : null,
        snow ? h(Lights, null) : null,
        snow ? h('div', { className: 'dsh-xmas-hat-host' }, h(SantaHat, null)) : null,
        wish ? h('div', { className: 'dsh-xmas-card', role: 'status' }, wish) : null,
        h('button', {
          type: 'button',
          className: 'dsh-xmas-santa',
          title: snow ? '点我：圣诞祝福 / 隐藏雪景' : '显示圣诞雪景',
          'aria-label': snow ? '圣诞祝福' : '显示圣诞雪景',
          onDoubleClick: (e) => { e.stopPropagation(); setSnow(false); },
          onClick: onClick,
        }, '🎅'),
      );
    }

    return {
      inject: ['slots'],
      apply(ctx) {
        ctx.effect(() => {
          const style = document.createElement('style');
          style.setAttribute('data-plugin', 'dsh-christmas');
          style.textContent = CSS;
          document.head.appendChild(style);
          return () => { style.remove(); };
        }, 'dsh-christmas: styles');
        ctx.slots.inject('shell.overlay', () => ctx.slots.register({
          name: 'shell.overlay', id: 'dsh-christmas', order: 50,
        }, Christmas));
      },
    };
  },
});
