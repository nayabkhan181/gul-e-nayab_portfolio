document.addEventListener('DOMContentLoaded', () => {
    document.documentElement.classList.add('js-ready');

    initPreloader();
    initThemeToggle();
    initMobileMenu();
    initBackgroundParticles();
    initHeroTypewriter();
    initSpotlightCards();
    initCodeTabs();
    initFilterButtons('[data-skill-filter]', '[data-skill-category]', 'skillCategory');
    initFilterButtons('[data-project-filter]', '[data-project-category]', 'projectCategory');
    initScrollFeatures();
    initComingSoonModal();
    initContactForm();
    initChatbot();
});

function initPreloader() {
    const preloader = document.getElementById('nkPreloader');
    const bar = document.getElementById('nkPreloaderBar');
    if (!preloader) return;

    const prefersReduced =
        window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) {
        preloader.style.display = 'none';
        return;
    }

    document.body.style.overflow = 'hidden';

    let progress = 20;
    if (bar) bar.style.width = `${progress}%`;

    const tickTimer = setInterval(() => {
        if (progress < 88) {
            progress += Math.random() * 14 + 6;
            if (progress > 88) progress = 88;
            if (bar) bar.style.width = `${progress}%`;
        }
    }, 160);

    let finished = false;
    const hidePreloader = () => {
        if (finished) return;
        finished = true;
        clearInterval(tickTimer);

        if (bar) bar.style.width = '100%';
        setTimeout(() => {
            preloader.classList.add('is-done');
            document.body.style.overflow = '';
            setTimeout(() => {
                preloader.style.display = 'none';
            }, 500);
        }, 320);
    };

    const startTime = Date.now();
    const minDisplayMs = 650;

    const finishWhenReady = () => {
        const elapsed = Date.now() - startTime;
        const wait = Math.max(0, minDisplayMs - elapsed);
        setTimeout(hidePreloader, wait);
    };

    if (document.readyState === 'complete') {
        finishWhenReady();
    } else {
        window.addEventListener('load', finishWhenReady, { once: true });
    }

    setTimeout(hidePreloader, 2600);
}

function initThemeToggle() {
    const toggles = document.querySelectorAll('[data-theme-toggle]');
    toggles.forEach((btn) => {
        btn.addEventListener('click', () => {
            const isDark = document.documentElement.classList.contains('dark');
            const next = isDark ? 'light' : 'dark';
            document.documentElement.classList.toggle('dark', next === 'dark');
            document.documentElement.setAttribute('data-theme', next);
            localStorage.setItem('nk-theme', next);
        });
    });
}

function initMobileMenu() {
    const menuBtn = document.getElementById('mobileMenuBtn');
    const drawer = document.getElementById('mobileNavDrawer');
    if (!menuBtn || !drawer) return;

    menuBtn.addEventListener('click', () => {
        const isHidden = drawer.classList.toggle('hidden');
        menuBtn.setAttribute('aria-expanded', String(!isHidden));
    });

    drawer.querySelectorAll('a').forEach((link) => {
        link.addEventListener('click', () => {
            drawer.classList.add('hidden');
            menuBtn.setAttribute('aria-expanded', 'false');
        });
    });
}

function initCodeTabs() {
    const tabs = document.querySelectorAll('[data-code-tab]');
    const panes = document.querySelectorAll('[data-code-pane]');
    if (!tabs.length || !panes.length) return;

    const prefersReduced =
        window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let activeTimer = null;

    // Cache original highlighted HTML & build syntax-preserving character tokens per pane
    const paneTokens = new Map();
    panes.forEach((pane) => {
        const codeEl = pane.querySelector('code');
        if (!codeEl) return;
        pane.dataset.originalHtml = codeEl.innerHTML;
        paneTokens.set(pane, extractCodeTokens(codeEl));
    });

    const stopTyping = () => {
        if (activeTimer) {
            clearTimeout(activeTimer);
            activeTimer = null;
        }
    };

    const typeCodePane = (pane) => {
        stopTyping();
        const codeEl = pane.querySelector('code');
        if (!codeEl) return;

        if (prefersReduced) {
            codeEl.innerHTML = pane.dataset.originalHtml || codeEl.innerHTML;
            return;
        }

        const tokens = paneTokens.get(pane) || [];
        codeEl.innerHTML = '';

        const cursor = document.createElement('span');
        cursor.className = 'code-editor-cursor';
        cursor.setAttribute('aria-hidden', 'true');
        codeEl.appendChild(cursor);

        let index = 0;
        let currentSpan = null;
        let currentClass = null;

        const step = () => {
            if (!pane.classList.contains('is-active')) {
                activeTimer = null;
                return;
            }
            if (index >= tokens.length) {
                activeTimer = setTimeout(() => {
                    if (pane.classList.contains('is-active')) {
                        typeCodePane(pane);
                    }
                }, 2500);
                return;
            }

            const token = tokens[index];
            index += 1;

            if (token.ch === '\n') {
                currentSpan = null;
                currentClass = null;
                codeEl.insertBefore(document.createTextNode('\n'), cursor);
                activeTimer = setTimeout(step, 85);
                return;
            }

            if (token.className) {
                if (!currentSpan || currentClass !== token.className) {
                    currentSpan = document.createElement('span');
                    currentSpan.className = token.className;
                    currentClass = token.className;
                    codeEl.insertBefore(currentSpan, cursor);
                }
                currentSpan.textContent += token.ch;
            } else {
                currentSpan = null;
                currentClass = null;
                const prev = cursor.previousSibling;
                if (prev && prev.nodeType === Node.TEXT_NODE) {
                    prev.textContent += token.ch;
                } else {
                    codeEl.insertBefore(document.createTextNode(token.ch), cursor);
                }
            }

            const delay = token.ch === ' ' ? 8 : 18;
            activeTimer = setTimeout(step, delay);
        };

        step();
    };

    tabs.forEach((tab) => {
        tab.addEventListener('click', () => {
            const target = tab.dataset.codeTab;
            tabs.forEach((t) => {
                const active = t === tab;
                t.classList.toggle('is-active', active);
                t.setAttribute('aria-selected', String(active));
            });

            let activePane = null;
            panes.forEach((pane) => {
                const isMatch = pane.dataset.codePane === target;
                pane.classList.toggle('is-active', isMatch);
                if (isMatch) activePane = pane;
            });

            if (activePane) {
                typeCodePane(activePane);
            }
        });
    });

    const initialPane = document.querySelector('.code-pane.is-active');
    if (initialPane) {
        const hasPreloader = Boolean(document.getElementById('nkPreloader'));
        const startDelay = prefersReduced ? 0 : hasPreloader ? 950 : 250;
        setTimeout(() => {
            if (initialPane.classList.contains('is-active')) {
                typeCodePane(initialPane);
            }
        }, startDelay);
    }
}

function extractCodeTokens(rootEl) {
    const tokens = [];
    const walk = (node, className) => {
        if (node.nodeType === Node.TEXT_NODE) {
            for (const ch of node.textContent) {
                tokens.push({ ch, className });
            }
            return;
        }
        if (node.nodeType === Node.ELEMENT_NODE) {
            const nextClass = node.className || className;
            node.childNodes.forEach((child) => walk(child, nextClass));
        }
    };
    rootEl.childNodes.forEach((child) => walk(child, ''));
    return tokens;
}

function initFilterButtons(buttonSelector, itemSelector, datasetKey) {
    const buttons = document.querySelectorAll(buttonSelector);
    const items = document.querySelectorAll(itemSelector);
    if (!buttons.length || !items.length) return;

    const filterAttr = buttonSelector.replace(/[\[\]]/g, '').replace('data-', '');
    const camelFilterKey = filterAttr.replace(/-([a-z])/g, (_, char) => char.toUpperCase());

    buttons.forEach((btn) => {
        btn.addEventListener('click', () => {
            const selected = btn.dataset[camelFilterKey];
            buttons.forEach((b) => b.classList.toggle('is-active', b === btn));

            items.forEach((item) => {
                const match = selected === 'all' || item.dataset[datasetKey] === selected;
                item.classList.toggle('is-hidden', !match);
                item.classList.remove('filter-anim-in');
                if (match) {
                    item.classList.add('is-visible');
                    void item.offsetWidth;
                    item.classList.add('filter-anim-in');
                }
            });
        });
    });
}

function initScrollFeatures() {
    const header = document.getElementById('siteHeader');
    const backToTop = document.getElementById('backToTop');
    const scrollProgress = document.getElementById('scrollProgress');
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nk-nav-link');

    const updateOnScroll = () => {
        const y = window.scrollY;
        if (scrollProgress) {
            const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
            const pct = maxScroll > 0 ? Math.min(100, (y / maxScroll) * 100) : 0;
            scrollProgress.style.width = `${pct}%`;
        }
        if (header) {
            header.classList.toggle('is-scrolled', y > 24);
        }
        if (backToTop) {
            backToTop.classList.toggle('is-visible', y > 450);
        }

        let currentId = '';
        sections.forEach((sec) => {
            const top = sec.offsetTop - 130;
            if (y >= top) {
                currentId = sec.getAttribute('id');
            }
        });

        navLinks.forEach((link) => {
            const href = link.getAttribute('href') || '';
            link.classList.toggle('is-active', Boolean(currentId && href.endsWith(`#${currentId}`)));
        });
    };

    window.addEventListener('scroll', updateOnScroll, { passive: true });
    updateOnScroll();

    if (backToTop) {
        backToTop.addEventListener('click', () => {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    const revealElements = document.querySelectorAll('.reveal');
    // Apply smooth staggered reveal delays per parent container
    const parentCounts = new WeakMap();
    revealElements.forEach((el) => {
        const parent = el.parentElement;
        const idx = parentCounts.get(parent) || 0;
        parentCounts.set(parent, idx + 1);
        el.style.setProperty('--reveal-delay', `${Math.min(idx * 70, 350)}ms`);
    });

    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('is-visible');
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12, rootMargin: '0px 0px -30px 0px' }
        );
        revealElements.forEach((el) => observer.observe(el));
    } else {
        revealElements.forEach((el) => el.classList.add('is-visible'));
    }
}

function initHeroTypewriter() {
    const el = document.getElementById('heroTypewriter');
    if (!el) return;

    const prefersReduced =
        window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) return;

    const rawRoles = el.dataset.roles || el.textContent || '';
    const roles = rawRoles
        .split('|')
        .map((r) => r.trim())
        .filter(Boolean);
    if (roles.length < 2) return;

    let roleIndex = 0;
    let charIndex = roles[0].length;
    let isDeleting = true;

    const tick = () => {
        const current = roles[roleIndex];
        if (isDeleting) {
            charIndex -= 1;
            el.textContent = current.slice(0, Math.max(0, charIndex));
            if (charIndex <= 0) {
                isDeleting = false;
                roleIndex = (roleIndex + 1) % roles.length;
                setTimeout(tick, 320);
                return;
            }
            setTimeout(tick, 36);
        } else {
            charIndex += 1;
            el.textContent = current.slice(0, charIndex);
            if (charIndex >= current.length) {
                isDeleting = true;
                setTimeout(tick, 2200);
                return;
            }
            setTimeout(tick, 62);
        }
    };

    setTimeout(tick, 2200);
}

function initSpotlightCards() {
    const prefersReduced =
        window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) return;

    document.querySelectorAll('.spotlight-card').forEach((card) => {
        card.addEventListener('mousemove', (event) => {
            const rect = card.getBoundingClientRect();
            const x = event.clientX - rect.left;
            const y = event.clientY - rect.top;
            card.style.setProperty('--mx', `${x}px`);
            card.style.setProperty('--my', `${y}px`);
        });
    });
}

function initContactForm() {
    const form = document.getElementById('contactForm');
    if (!form) return;

    const feedbackBox = document.getElementById('contactFeedback');
    const submitBtn = document.getElementById('contactSubmitBtn');

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        clearFieldErrors(form);

        const formData = new FormData(form);
        const name = (formData.get('name') || '').toString().trim();
        const email = (formData.get('email') || '').toString().trim();
        const subject = (formData.get('subject') || '').toString().trim();
        const message = (formData.get('message') || '').toString().trim();

        const errors = {};
        if (!name) errors.name = ['Please enter your name.'];
        if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
            errors.email = ['Please enter a valid email address.'];
        }
        if (!subject) errors.subject = ['Please enter a subject.'];
        if (!message) errors.message = ['Please enter your message.'];

        if (Object.keys(errors).length > 0) {
            showFeedback(feedbackBox, 'Please review your inputs.', 'error');
            Object.entries(errors).forEach(([field, msgs]) => {
                const target = form.querySelector(`[data-error-for="${field}"]`);
                if (target) target.textContent = msgs.join(' ');
            });
            return;
        }

        if (submitBtn) {
            submitBtn.disabled = true;
        }

        try {
            if (window.location.protocol.startsWith('http') && window.fetch) {
                if (!formData.has('form-name')) {
                    formData.append('form-name', form.getAttribute('name') || 'contact');
                }
                const response = await fetch('/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: new URLSearchParams(formData).toString(),
                });
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
            }
            showFeedback(
                feedbackBox,
                'Thank you! Your message has been received.',
                'success'
            );
            form.reset();
        } catch (err) {
            showFeedback(
                feedbackBox,
                'Message prepared! Note: form submissions are active when deployed on Netlify.',
                'success'
            );
        } finally {
            if (submitBtn) {
                submitBtn.disabled = false;
            }
        }
    });
}

function clearFieldErrors(form) {
    form.querySelectorAll('[data-error-for]').forEach((el) => {
        el.textContent = '';
    });
}

function showFeedback(box, message, type) {
    if (!box) return;
    box.textContent = message;
    box.className = `nk-alert nk-alert--${type} px-4 py-3 rounded-xl mb-5 text-sm border`;
}

function initChatbot() {
    const toggleBtn = document.getElementById('nkChatToggle');
    const chatWindow = document.getElementById('nkChatWindow');
    const closeBtn = document.getElementById('nkChatClose');
    const clearBtn = document.getElementById('nkChatClear');
    const openIcon = document.getElementById('nkChatIconOpen');
    const closeIcon = document.getElementById('nkChatIconClose');
    const messagesBox = document.getElementById('nkChatMessages');
    const quickPrompts = document.getElementById('nkChatQuickPrompts');
    const chatForm = document.getElementById('nkChatForm');
    const chatInput = document.getElementById('nkChatInput');
    const chatSend = document.getElementById('nkChatSend');

    if (!toggleBtn || !chatWindow || !chatForm || !chatInput || !messagesBox) return;

    const chatUrl = chatForm.dataset.chatUrl;
    const history = [];
    let isBusy = false;

    const setOpen = (open) => {
        chatWindow.classList.toggle('hidden', !open);
        chatWindow.classList.toggle('flex', open);
        chatWindow.classList.toggle('is-opening', open);
        toggleBtn.classList.toggle('is-open', open);
        chatWindow.setAttribute('aria-hidden', String(!open));
        toggleBtn.setAttribute('aria-expanded', String(open));
        if (openIcon && closeIcon) {
            openIcon.classList.toggle('hidden', open);
            closeIcon.classList.toggle('hidden', !open);
        }
        if (open) {
            setTimeout(() => chatInput.focus(), 60);
        }
    };

    toggleBtn.addEventListener('click', () => {
        const isClosed = chatWindow.classList.contains('hidden');
        setOpen(isClosed);
    });

    if (closeBtn) {
        closeBtn.addEventListener('click', () => setOpen(false));
    }

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && !chatWindow.classList.contains('hidden')) {
            setOpen(false);
        }
    });

    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            history.length = 0;
            const nodes = Array.from(messagesBox.children);
            nodes.forEach((node, idx) => {
                if (idx > 0 && node.id !== 'nkChatQuickPrompts') {
                    node.remove();
                }
            });
            if (quickPrompts) {
                quickPrompts.classList.remove('hidden');
            }
        });
    }

    document.querySelectorAll('.nk-quick-chip').forEach((chip) => {
        chip.addEventListener('click', () => {
            const prompt = chip.dataset.prompt || '';
            if (!prompt || isBusy) return;
            submitUserMessage(prompt);
        });
    });

    chatInput.addEventListener('input', () => {
        chatInput.style.height = 'auto';
        chatInput.style.height = `${Math.min(chatInput.scrollHeight, 112)}px`;
    });

    chatInput.addEventListener('keydown', (event) => {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            chatForm.requestSubmit();
        }
    });

    chatForm.addEventListener('submit', (event) => {
        event.preventDefault();
        const text = chatInput.value.trim();
        if (!text || isBusy) return;
        submitUserMessage(text);
    });

    async function submitUserMessage(text) {
        if (quickPrompts) {
            quickPrompts.classList.add('hidden');
        }

        appendUserBubble(text);
        chatInput.value = '';
        chatInput.style.height = 'auto';

        isBusy = true;
        if (chatSend) chatSend.disabled = true;
        const typingEl = appendTypingIndicator();

        try {
            if (chatUrl === 'static') {
                await new Promise((resolve) => setTimeout(resolve, 350));
                const reply = getStaticBotReply(text);
                typingEl.remove();
                history.push({ role: 'user', content: text });
                history.push({ role: 'assistant', content: reply });
                appendAssistantBubble(reply, 'Static Assistant');
                return;
            }

            const csrfToken =
                chatForm.querySelector('[name=csrfmiddlewaretoken]')?.value ||
                getCookie('csrftoken') ||
                '';
            const response = await fetch(chatUrl, {
                method: 'POST',
                credentials: 'same-origin',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                    'X-Requested-With': 'XMLHttpRequest',
                },
                body: JSON.stringify({
                    message: text,
                    history: history.slice(-10),
                }),
            });

            const rawText = await response.text();
            let data = null;
            try {
                data = JSON.parse(rawText);
            } catch (parseErr) {
                data = null;
            }
            typingEl.remove();

            if (response.ok && data && data.success) {
                history.push({ role: 'user', content: text });
                history.push({ role: 'assistant', content: data.reply });
                appendAssistantBubble(data.reply, data.model);
            } else {
                const errMsg =
                    (data && data.error) ||
                    `Request failed (HTTP ${response.status}). Check server logs or API key.`;
                appendErrorBubble(errMsg);
            }
        } catch (err) {
            typingEl.remove();
            appendErrorBubble('Network error while contacting the AI assistant.');
        } finally {
            isBusy = false;
            if (chatSend) chatSend.disabled = false;
            scrollMessagesToBottom();
        }
    }

    function getStaticBotReply(query) {
        const q = query.toLowerCase();
        if (q.includes('skill') || q.includes('tech') || q.includes('stack')) {
            return (
                "**Nayab Khan's Core Technical Skills:**\n\n" +
                "- **Backend:** Python, Django (MVT), SQLite, REST APIs\n" +
                "- **Frontend:** HTML5, CSS3, JavaScript, Tailwind CSS, Bootstrap\n" +
                "- **Deployment & Tools:** Git, GitHub, Netlify, Firebase\n\n" +
                "Scroll to the **Skills** section (`#skills`) for the full breakdown."
            );
        }
        if (q.includes('service') || q.includes('offer') || q.includes('hire')) {
            return (
                "**Services Offered:**\n\n" +
                "- Full-Stack Django Web Applications\n" +
                "- Responsive Frontend Development\n" +
                "- Backend API & Database Architecture\n" +
                "- Portfolio & Static Site Deployment\n\n" +
                "Use the **Contact** form (`#contact`) to discuss your project!"
            );
        }
        if (q.includes('django') || q.includes('example') || q.includes('code')) {
            return (
                "Here is a clean Django view example:\n\n" +
                "```python\n" +
                "from django.shortcuts import render\n\n" +
                "def home(request):\n" +
                "    return render(request, 'portfolio/home.html', {\n" +
                "        'title': 'Gul E Nayab Portfolio',\n" +
                "    })\n" +
                "```"
            );
        }
        if (q.includes('project')) {
            return (
                "You can explore all featured projects in the **Projects** section (`#projects`) and click any project card to view its dedicated detail page."
            );
        }
        if (q.includes('contact') || q.includes('email') || q.includes('reach')) {
            return (
                "You can reach out directly via the **Contact Me** section (`#contact`) at the bottom of the page."
            );
        }
        return (
            "Hi! I'm **Nayab Khan's portfolio assistant** (running in static mode on Netlify).\n\n" +
            "You can ask me about **technical skills**, **services**, **projects**, **Django examples**, or how to **contact** Nayab."
        );
    }

    function appendUserBubble(text) {
        const wrapper = document.createElement('div');
        wrapper.className = 'flex justify-end chat-msg-enter';

        const bubble = document.createElement('div');
        bubble.className = 'max-w-[85%] rounded-2xl rounded-tr-sm bg-gradient-to-br from-emerald-400 to-emerald-500 text-[#052015] font-medium px-3.5 py-2.5 text-sm shadow-sm whitespace-pre-wrap';
        bubble.textContent = text;

        wrapper.appendChild(bubble);
        messagesBox.appendChild(wrapper);
        scrollMessagesToBottom();
    }

    function appendAssistantBubble(markdownText, modelName) {
        const wrapper = document.createElement('div');
        wrapper.className = 'flex items-start gap-2.5 chat-msg-enter';

        const avatar = document.createElement('div');
        avatar.className = 'w-7 h-7 shrink-0 rounded-lg bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-display font-bold text-[11px] flex items-center justify-center mt-0.5';
        avatar.textContent = 'NK';

        const bubble = document.createElement('div');
        bubble.className = 'max-w-[85%] rounded-2xl rounded-tl-sm bg-slate-100 dark:bg-elevated border border-slate-200/80 dark:border-white/10 px-3.5 py-2.5 text-slate-800 dark:text-slate-200';

        const content = document.createElement('div');
        content.className = 'chat-markdown';
        content.innerHTML = renderSafeMarkdown(markdownText);

        enhanceCodeBlocks(content);
        enhanceLinks(content);
        bubble.appendChild(content);

        if (modelName) {
            const meta = document.createElement('div');
            meta.className = 'mt-1.5 pt-1 border-t border-slate-200/70 dark:border-white/10 font-mono text-[10px] text-slate-400';
            meta.textContent = modelName;
            bubble.appendChild(meta);
        }

        wrapper.appendChild(avatar);
        wrapper.appendChild(bubble);
        messagesBox.appendChild(wrapper);
        scrollMessagesToBottom();
    }

    function appendErrorBubble(errorText) {
        const wrapper = document.createElement('div');
        wrapper.className = 'chat-msg-enter rounded-xl border border-rose-400/40 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-600 dark:text-rose-300';
        wrapper.textContent = errorText;
        messagesBox.appendChild(wrapper);
        scrollMessagesToBottom();
    }

    function appendTypingIndicator() {
        const wrapper = document.createElement('div');
        wrapper.className = 'flex items-start gap-2.5 chat-msg-enter';
        wrapper.innerHTML = `
            <div class="w-7 h-7 shrink-0 rounded-lg bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-display font-bold text-[11px] flex items-center justify-center mt-0.5">NK</div>
            <div class="rounded-2xl rounded-tl-sm bg-slate-100 dark:bg-elevated border border-slate-200/80 dark:border-white/10 px-4 py-2.5">
                <div class="typing-dots" aria-label="Assistant is typing"><span></span><span></span><span></span></div>
            </div>
        `;
        messagesBox.appendChild(wrapper);
        scrollMessagesToBottom();
        return wrapper;
    }

    function scrollMessagesToBottom() {
        messagesBox.scrollTop = messagesBox.scrollHeight;
    }
}

function renderSafeMarkdown(markdownText) {
    let rawHtml = '';
    if (typeof marked !== 'undefined' && typeof marked.parse === 'function') {
        rawHtml = marked.parse(markdownText, { breaks: true, gfm: true });
    } else {
        rawHtml = fallbackMarkdownToHtml(markdownText);
    }

    if (typeof DOMPurify !== 'undefined' && typeof DOMPurify.sanitize === 'function') {
        return DOMPurify.sanitize(rawHtml);
    }
    return rawHtml;
}

function fallbackMarkdownToHtml(text) {
    const escaped = text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');

    const withCodeBlocks = escaped.replace(/```[\w-]*\n([\s\S]*?)```/g, (_, code) => {
        return `<pre><code>${code}</code></pre>`;
    });

    return withCodeBlocks
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/\*([^*]+)\*/g, '<em>$1</em>')
        .replace(/^### (.*)$/gm, '<h3>$1</h3>')
        .replace(/^## (.*)$/gm, '<h2>$1</h2>')
        .replace(/^# (.*)$/gm, '<h1>$1</h1>')
        .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+|#[^\s)]+)\)/g, '<a href="$2">$1</a>')
        .replace(/\n{2,}/g, '</p><p>')
        .replace(/\n/g, '<br>')
        .replace(/^(.*)$/, '<p>$1</p>');
}

function enhanceCodeBlocks(container) {
    container.querySelectorAll('pre').forEach((pre) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'chat-code-copy';
        btn.textContent = 'Copy';
        btn.addEventListener('click', async () => {
            const codeText = pre.querySelector('code')?.textContent || pre.textContent;
            try {
                await navigator.clipboard.writeText(codeText);
                btn.textContent = 'Copied';
                setTimeout(() => { btn.textContent = 'Copy'; }, 1500);
            } catch (e) {
                btn.textContent = 'Failed';
            }
        });
        pre.appendChild(btn);
    });
}

function getCookie(name) {
    const cookieValue = document.cookie
        .split('; ')
        .find((row) => row.startsWith(`${name}=`));
    return cookieValue ? decodeURIComponent(cookieValue.split('=')[1]) : '';
}

function enhanceLinks(container) {
    container.querySelectorAll('a').forEach((link) => {
        const href = link.getAttribute('href') || '';
        if (href.startsWith('http://') || href.startsWith('https://')) {
            link.setAttribute('target', '_blank');
            link.setAttribute('rel', 'noopener noreferrer');
        }
    });
}

function initBackgroundParticles() {
    const canvas = document.getElementById('bgParticlesCanvas');
    if (!canvas) return;

    const prefersReduced =
        window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let width = 0;
    let height = 0;
    let particles = [];
    const mouse = { x: null, y: null };

    const setupSize = () => {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = Math.floor(width * dpr);
        canvas.height = Math.floor(height * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        const count = width < 640 ? 28 : width < 1024 ? 44 : 62;
        particles = Array.from({ length: count }, (_, idx) => ({
            x: Math.random() * width,
            y: Math.random() * height,
            vx: (Math.random() - 0.5) * 0.48,
            vy: (Math.random() - 0.5) * 0.48,
            r: Math.random() * 2 + 1.1,
            tone: idx % 5 === 0 ? 'amber' : idx % 3 === 0 ? 'cyan' : 'emerald',
        }));
    };

    window.addEventListener('resize', setupSize, { passive: true });
    window.addEventListener(
        'mousemove',
        (event) => {
            mouse.x = event.clientX;
            mouse.y = event.clientY;
        },
        { passive: true }
    );
    window.addEventListener(
        'mouseleave',
        () => {
            mouse.x = null;
            mouse.y = null;
        },
        { passive: true }
    );

    setupSize();

    const draw = () => {
        ctx.clearRect(0, 0, width, height);
        const isDark = document.documentElement.classList.contains('dark');
        const linkDist = 135;

        for (let i = 0; i < particles.length; i++) {
            const p = particles[i];
            p.x += p.vx;
            p.y += p.vy;

            if (p.x < -10) p.x = width + 10;
            if (p.x > width + 10) p.x = -10;
            if (p.y < -10) p.y = height + 10;
            if (p.y > height + 10) p.y = -10;

            if (mouse.x !== null && mouse.y !== null) {
                const dx = mouse.x - p.x;
                const dy = mouse.y - p.y;
                const dist = Math.hypot(dx, dy);
                if (dist > 10 && dist < 170) {
                    p.x += (dx / dist) * 0.25;
                    p.y += (dy / dist) * 0.25;
                }
            }

            let dotColor = isDark ? 'rgba(52, 211, 153, 0.55)' : 'rgba(5, 150, 105, 0.42)';
            if (p.tone === 'amber') {
                dotColor = isDark ? 'rgba(251, 191, 36, 0.48)' : 'rgba(217, 119, 6, 0.35)';
            } else if (p.tone === 'cyan') {
                dotColor = isDark ? 'rgba(56, 189, 248, 0.48)' : 'rgba(2, 132, 199, 0.35)';
            }

            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = dotColor;
            ctx.fill();

            for (let j = i + 1; j < particles.length; j++) {
                const q = particles[j];
                const d = Math.hypot(p.x - q.x, p.y - q.y);
                if (d < linkDist) {
                    const alpha = (1 - d / linkDist) * (isDark ? 0.18 : 0.12);
                    ctx.beginPath();
                    ctx.moveTo(p.x, p.y);
                    ctx.lineTo(q.x, q.y);
                    ctx.strokeStyle = isDark
                        ? `rgba(52, 211, 153, ${alpha})`
                        : `rgba(5, 150, 105, ${alpha})`;
                    ctx.lineWidth = 1;
                    ctx.stroke();
                }
            }
        }

        requestAnimationFrame(draw);
    };

    requestAnimationFrame(draw);
}

function initComingSoonModal() {
    const modal = document.getElementById('nkComingSoonModal');
    const heading = document.getElementById('comingSoonHeading');
    const badge = document.getElementById('comingSoonBadge');
    const message = document.getElementById('comingSoonMessage');
    const detailsLink = document.getElementById('comingSoonDetailsLink');
    const contactLink = document.getElementById('comingSoonContactLink');
    const closeX = document.getElementById('comingSoonCloseX');
    const dismissBtn = document.getElementById('comingSoonDismiss');
    if (!modal) return;

    const closeModal = () => {
        modal.classList.add('hidden');
        modal.classList.remove('flex');
        modal.setAttribute('aria-hidden', 'true');
    };

    const openModal = ({ linkType, projectTitle, projectUrl }) => {
        if (badge) badge.textContent = `${linkType} • Coming Soon`;
        if (heading) heading.textContent = `${linkType} Coming Soon`;
        if (message) {
            message.textContent =
                `The ${linkType.toLowerCase()} for "${projectTitle}" is currently being prepared and will be published soon. You can view the full project overview or request a live walkthrough.`;
        }
        if (detailsLink) {
            if (projectUrl) {
                detailsLink.setAttribute('href', projectUrl);
                detailsLink.classList.remove('hidden');
            } else {
                detailsLink.classList.add('hidden');
            }
        }
        modal.classList.remove('hidden');
        modal.classList.add('flex');
        modal.setAttribute('aria-hidden', 'false');
    };

    document.querySelectorAll('[data-coming-soon-btn]').forEach((btn) => {
        btn.addEventListener('click', () => {
            openModal({
                linkType: btn.dataset.linkType || 'Project Link',
                projectTitle: btn.dataset.projectTitle || 'this project',
                projectUrl: btn.dataset.projectUrl || '',
            });
        });
    });

    if (closeX) closeX.addEventListener('click', closeModal);
    if (dismissBtn) dismissBtn.addEventListener('click', closeModal);
    if (contactLink) contactLink.addEventListener('click', closeModal);

    modal.addEventListener('click', (event) => {
        if (event.target === modal) closeModal();
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && !modal.classList.contains('hidden')) {
            closeModal();
        }
    });
}
