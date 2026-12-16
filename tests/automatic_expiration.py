#!/usr/bin/env python3
"""Apply automatic expiration to the existing church website. Run from project root."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent if Path(__file__).resolve().parent.name == 'tests' else Path.cwd()

CLOCK = '''    // Automatic expiration: compare wall-clock times in the church timezone.
    function churchNow(timezone, instant = new Date()) {
        const parts = Object.fromEntries(new Intl.DateTimeFormat("en-US", {
            timeZone: timezone, year: "numeric", month: "2-digit", day: "2-digit",
            hour: "2-digit", minute: "2-digit", hourCycle: "h23"
        }).formatToParts(instant).map(part => [part.type, part.value]));
        return `${parts.year}-${parts.month}-${parts.day}T${parts.hour}:${parts.minute}`;
    }

    function validDeadline(value) {
        if (typeof value !== "string" || !/^\\d{4}-\\d{2}-\\d{2}T(?:[01]\\d|2[0-3]):[0-5]\\d$/.test(value)) return false;
        const date = new Date(`${value}:00Z`);
        return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 16) === value;
    }

'''

ANNOUNCEMENT_RENDER = '''        // Linked announcements expire with the special event, unless an explicit
        // expiresAt overrides it. Missing or invalid deadlines stay active.
        let eventConfig = null;
        if (announcements.some(item => item.eventId && !item.expiresAt)) {
            try {
                const response = await fetch("../data/events.json", { cache: "no-store" });
                if (!response.ok) throw new Error(`HTTP ${response.status}`);
                eventConfig = await response.json();
            } catch (error) {
                console.warn("Unable to load linked event deadlines:", error);
            }
        }
        const timezone = eventConfig?.timezone || "America/Chicago";

        function deadline(item) {
            if (item.expiresAt != null) return validDeadline(item.expiresAt) ? item.expiresAt : null;
            const event = eventConfig?.specialEvents?.find(event => event.id === item.eventId);
            const value = event && `${event.date}T${event.endTime}`;
            return validDeadline(value) ? value : null;
        }

        const archiveContainer = archive?.querySelector(".archive-container");
        const records = announcements.map(item => ({
            item, card: createAnnouncement(item), expiresAt: deadline(item), state: null
        }));
        let cleanCurrent = null;
        let cleanArchive = null;

        function archiveDestination(year) {
            const groups = Array.from(archiveContainer.querySelectorAll(":scope > details"));
            const groupYear = group => group.dataset.autoYear || group.querySelector(".announcement-card[data-date]")?.dataset.date?.slice(0, 4);
            let group = groups.find(group => groupYear(group) === year);
            if (!group) {
                group = createElement("details", "archive-year");
                group.dataset.autoYear = year;
                const summary = createElement("summary", "", fill(t("expiration_year", "{year} Announcements"), {year}));
                group.append(summary, createElement("div", "archive-content"));
                const next = groups.find(group => groupYear(group) && groupYear(group) < year);
                archiveContainer.insertBefore(group, next || null);
                document.addEventListener("church-language-changed", () => {
                    summary.textContent = fill(t("expiration_year", "{year} Announcements"), {year});
                });
            }
            return group.querySelector(".archive-content") || group;
        }

        function refreshAnnouncements() {
            const now = churchNow(timezone);
            let changed = false;
            records.forEach(record => {
                const expired = Boolean(record.expiresAt && record.expiresAt <= now);
                const state = expired && archiveContainer ? "archived" : record.item.important === true ? "alert" : "current";
                if (state === record.state) return;
                changed = true;
                record.state = state;
                const {card, item} = record;
                card.dataset.status = state === "archived" ? "archived" : "active";
                card.classList.toggle("announcement-archived", state === "archived");
                card.classList.toggle("announcement-important", state === "alert");
                card.querySelector(".announcement-badge").textContent = state === "alert" ? t("important_update", "Important Update") : formatCategory(item.category);
                card.hidden = false;
                const oldFooter = card.querySelector(".auto-archive-footer");
                if (oldFooter) oldFooter.remove();
                if (state === "archived") {
                    const footer = createElement("footer", "announcement-footer auto-archive-footer");
                    footer.appendChild(createElement("span", "announcement-status", t("expiration_archived", "Archived")));
                    card.appendChild(footer);
                    archiveDestination(item.date.slice(0, 4)).appendChild(card);
                } else {
                    (state === "alert" ? alertsContainer : announcementsList).appendChild(card);
                }
            });
            if (!changed && cleanArchive !== null) return;
            if (noAlerts) noAlerts.hidden = Boolean(alertsContainer.querySelector(".announcement-card"));
            if (noAnnouncements) noAnnouncements.hidden = Boolean(announcementsList.querySelector(".announcement-card"));

            // Rebuild filters only when cards move, and remove old listeners.
            const currentCategory = cleanCurrent?.() || "all";
            const archiveCategory = cleanArchive?.() || "all";
            cleanCurrent = initializeFilters(announcementsList, "Filter current announcements", announcementsList, "filter_current", currentCategory) || (() => "all");
            cleanArchive = archive && archiveContainer ? initializeFilters(archive, "Filter archived announcements", archiveContainer, "filter_archive", archiveCategory) || (() => "all") : (() => "all");
        }

        refreshAnnouncements();
        setInterval(refreshAnnouncements, 60000);
        window.addEventListener("focus", refreshAnnouncements);
        document.addEventListener("visibilitychange", () => {
            if (!document.hidden) refreshAnnouncements();
        });
'''


def replace_once(source, old, new, label):
    if source.count(old) != 1:
        raise ValueError(f'{label}: expected exactly one matching code block; no files written.')
    return source.replace(old, new, 1)


def calendar(source):
    if 'function validDeadline(' in source: return source
    source = replace_once(source, '    function getToday() {', CLOCK + '    function getToday() {', 'calendar clock')
    source = replace_once(source, 'fetch("../data/events.json")', 'fetch("../data/events.json", { cache: "no-store" })', 'calendar fetch')
    source = replace_once(source, '    function renderUpcomingEvents() {', '    let upcomingSignature = null;\n\n    function renderUpcomingEvents(force = true) {', 'calendar render')
    source = replace_once(source, '        const events = getEvents(start, end).slice(0, 6);', '''        const now = churchNow(timezone);
        const events = getEvents(start, end).filter(event => {
            const deadline = `${event.date}T${event.endTime}`;
            return validDeadline(deadline) && deadline > now;
        }).slice(0, 6);
        const signature = JSON.stringify(events.map(event => [event.id, event.date, event.startTime, event.endTime]));
        if (!force && signature === upcomingSignature) return;
        upcomingSignature = signature;''', 'calendar expiration')
    source = replace_once(source, '    renderUpcomingEvents();\n\n    document.addEventListener("church-language-changed"', '''    renderUpcomingEvents();
    setInterval(() => renderUpcomingEvents(false), 60000);
    window.addEventListener("focus", () => renderUpcomingEvents(false));
    document.addEventListener("visibilitychange", () => {
        if (!document.hidden) renderUpcomingEvents(false);
    });

    document.addEventListener("church-language-changed"''', 'calendar refresh')
    return source


def announcements(source):
    if 'function validDeadline(' in source: return source
    source = replace_once(source, '    function createElement(tag, className, text) {', CLOCK + '    function createElement(tag, className, text) {', 'announcement clock')
    source = replace_once(source, 'badge.textContent = announcement.important ? t("important_update", "Important Update") : formatCategory(announcement.category);', '''badge.textContent = announcement.important && card.dataset.status !== "archived" ? t("important_update", "Important Update") : formatCategory(announcement.category);
            const archivedLabel = card.querySelector(".auto-archive-footer .announcement-status");
            if (archivedLabel) archivedLabel.textContent = t("expiration_archived", "Archived");''', 'archive language')
    source = replace_once(source, 'function initializeFilters(container, label, before, labelKey) {', 'function initializeFilters(container, label, before, labelKey, initialCategory = "all") {', 'filter signature')
    source = replace_once(source, '        filterAnnouncements("all");\n        document.addEventListener("church-language-changed", () => {', '''        filterAnnouncements(categories.includes(initialCategory) ? initialCategory : "all");
        const updateLanguage = () => {''', 'filter setup')
    source = replace_once(source, '            filterAnnouncements(activeCategory);\n        });', '''            filterAnnouncements(activeCategory);
        };
        document.addEventListener("church-language-changed", updateLanguage);
        return () => {
            document.removeEventListener("church-language-changed", updateLanguage);
            controls.remove();
            status.remove();
            cards.forEach(card => { card.hidden = false; });
            return activeCategory;
        };''', 'filter cleanup')
    # Move archive filter initialization into the live renderer. Keep old static cards.
    start = source.index('    if (archive) {\n\n        const firstCard = archive.querySelector(')
    end = source.index('    /* =====================================\n       5. LOAD CURRENT ANNOUNCEMENTS', start)
    source = source[:start] + source[end:]
    source = replace_once(source, '"../data/announcements.json"\n        );', '"../data/announcements.json", { cache: "no-store" }\n        );', 'announcement fetch')
    start = source.index('        announcements.forEach(announcement => {')
    end = source.index('    } catch (error) {', start)
    return source[:start] + ANNOUNCEMENT_RENDER + '\n' + source[end:]


def main():
    updates = {}
    for filename, func in [('calendar.js', calendar), ('announcements.js', announcements)]:
        path = ROOT / 'js' / filename
        updates[path] = func(path.read_text(encoding='utf-8'))
    path = ROOT / 'js/homepage-events.js'
    text = path.read_text(encoding='utf-8')
    if 'fetch("data/events.json")' in text:
        text = replace_once(text, 'fetch("data/events.json")', 'fetch("data/events.json", { cache: "no-store" })', 'homepage fetch')
    updates[path] = text
    path = ROOT / 'data/announcements.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    events = json.loads((ROOT/'data/events.json').read_text(encoding='utf-8'))
    ids = {event['id'] for event in events['specialEvents']}
    for item in data['announcements']:
        if item['id'] == 'christmas-celebration-2026' and item['id'] in ids:
            item.setdefault('eventId', item['id'])
    updates[path] = json.dumps(data, ensure_ascii=False, indent=4) + '\n'
    for lang, year, archived in [('en','{year} Announcements','Archived'),('fr','Annonces de {year}','Archivée'),('sw','Matangazo ya {year}','Limehifadhiwa')]:
        path = ROOT / f'data/translations/{lang}.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        data.setdefault('media_ui', {}).update(expiration_year=year, expiration_archived=archived)
        updates[path] = json.dumps(data, ensure_ascii=False, indent=4) + '\n'
    for path, content in updates.items():
        if path.read_text(encoding='utf-8') != content:
            path.write_text(content, encoding='utf-8')
            print('UPDATED:', path.relative_to(ROOT))
        else:
            print('UNCHANGED:', path.relative_to(ROOT))
    print('Automatic expiration configured. Historical calendar events and archived announcements are preserved.')

if __name__ == '__main__':
    main()
