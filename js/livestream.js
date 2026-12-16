/* =========================================
   BODY OF CHRIST CHURCH
   Livestream and Worship Schedule
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const status = document.getElementById("broadcast-status");
    const statusText = document.getElementById("broadcast-status-text");

    const player = document.getElementById("embedded-player");
    const placeholder = document.getElementById("video-placeholder");
    const template = document.getElementById("youtube-player-template");

    const shareButton = document.getElementById("share-livestream");
    const refreshButton = document.getElementById("refresh-stream");
    const message = document.getElementById("player-message");

    if (!status || !statusText) return;

    // Multilingual UI: keep data identifiers and time calculations unchanged.
    const language = () => window.churchI18n?.language || "en";
    const locale = () => ({en: "en-US", fr: "fr-FR", sw: "sw-KE"}[language()] || "en-US");
    const t = (key, fallback) => window.churchI18n?.t(`media_ui.${key}`, fallback) ?? fallback;
    const localized = (record, field) => record.translations?.[language()]?.[field] ?? record[field] ?? "";
    const fill = (text, values) => text.replace(/\{(\w+)\}/g, (match, key) => values[key] ?? match);

    let playerFeedback = null;
    function showFeedback(key, fallback, values = {}) {
        playerFeedback = {key, fallback, values};
        if (message) message.textContent = fill(t(key, fallback), values);
    }


    /* =====================================
       1. CONFIGURATION
       ===================================== */

    const config = {

        timezone: "America/Chicago",

        serviceDay: 0,

        startHour: 13,

        endHour: 16,

        channelURL:
            "https://www.youtube.com/@bodyofchristchurchkanisala8089",

        // Enter the current YouTube video ID here.
        videoId: ""

    };

    const liveURL = `${config.channelURL}/live`;

    /* Automatic YouTube snapshot (public metadata only). */
    let youtubeSnapshot = null;
    let renderedVideo = "";
    let youtubeRequest = 0;
    const yt = (key, fallback) => window.churchI18n?.t(`youtube.${key}`, fallback) ?? fallback;
    const videoIdValid = value => typeof value === "string" && /^[A-Za-z0-9_-]{11}$/.test(value);
    function freshSnapshot() {
        const age = Date.now() - Date.parse(youtubeSnapshot?.updatedAt);
        return youtubeSnapshot?.available === true && age >= -300000 && age < 90 * 60000;
    }
    function currentLive() {
        return freshSnapshot() && videoIdValid(youtubeSnapshot?.live?.id) ? youtubeSnapshot.live : null;
    }
    function videoTitle(video) {
        return video.translations?.[language()]?.title || video.title || yt("video", "YouTube video");
    }
    function renderRecentVideos() {
        const grid = document.getElementById("sermon-grid");
        if (!grid) return;
        const videos = freshSnapshot() && Array.isArray(youtubeSnapshot.videos)
            ? youtubeSnapshot.videos.filter(v => v && videoIdValid(v.id)).slice(0, 6) : [];
        grid.replaceChildren();
        for (const video of videos) {
            const card = document.createElement("article");
            card.className = "archive-card";
            const heading = document.createElement("h3");
            heading.textContent = videoTitle(video);
            const link = document.createElement("a");
            link.href = `https://www.youtube.com/watch?v=${video.id}`;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.className = "btn btn-secondary";
            link.textContent = yt("watch", "Watch on YouTube");
            // Only accept actual YouTube thumbnail hosts.
            if (typeof video.thumbnail === "string" && /^https:\/\/(?:i\.ytimg\.com|img\.youtube\.com)\//.test(video.thumbnail)) {
                const img = document.createElement("img");
                img.src = video.thumbnail;
                img.alt = "";
                img.loading = "lazy";
                img.style.cssText = "width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px;margin-bottom:12px";
                card.append(img);
            }
            card.append(heading);
            const published = new Date(video.publishedAt);
            if (Number.isFinite(published.getTime())) {
                const time = document.createElement("time");
                time.dateTime = published.toISOString();
                time.textContent = new Intl.DateTimeFormat(locale(), {dateStyle:"medium",timeZone:config.timezone}).format(published);
                card.append(time);
            }
            card.append(link);
            grid.append(card);
        }
        grid.hidden = !videos.length;
    }
    function renderYouTube(force = false) {
        const live = currentLive();
        const nextId = live?.embeddable ? live.id : "";
        if (nextId !== renderedVideo || force) {
            renderedVideo = nextId;
            config.videoId = nextId;
            loadPlayer();
        }
        // When there is a confirmed live result, link to that exact video.
        document.querySelectorAll('.livestream-main a[href*="/live"], .livestream-main a[data-youtube-live]').forEach(link => {
            link.dataset.youtubeLive = "true";
            link.href = live ? `https://www.youtube.com/watch?v=${live.id}` : liveURL;
        });
        updateServiceStatus();
        renderRecentVideos();
    }
    async function refreshYouTube() {
        const request = ++youtubeRequest;
        try {
            const response = await fetch("../data/youtube.json", {cache:"no-store"});
            if (!response.ok) throw new Error("Snapshot unavailable");
            const data = await response.json();
            if (request !== youtubeRequest) return;
            youtubeSnapshot = data;
        } catch (error) {
            if (request !== youtubeRequest) return;
            youtubeSnapshot = null;
        }
        renderYouTube();
    }


    /* =====================================
       2. CENTRAL TIME UTILITIES
       ===================================== */

    const formatter = new Intl.DateTimeFormat("en-US", {

        timeZone: config.timezone,

        year: "numeric",
        month: "2-digit",
        day: "2-digit",

        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",

        hourCycle: "h23"

    });

    function getCentralParts(date) {

        return Object.fromEntries(

            formatter.formatToParts(date)

                .filter(part => part.type !== "literal")

                .map(part => [
                    part.type,
                    Number(part.value)
                ])

        );

    }

    function churchTimeToUTC(year, month, day, hour) {

        const target = Date.UTC(
            year, month - 1, day, hour
        );

        let guess = target;

        for (let attempt = 0; attempt < 3; attempt++) {

            const parts = getCentralParts(
                new Date(guess)
            );

            const local = Date.UTC(

                parts.year,
                parts.month - 1,
                parts.day,
                parts.hour,
                parts.minute,
                parts.second

            );

            const difference = target - local;

            guess += difference;

            if (difference === 0) break;

        }

        return new Date(guess);

    }


    /* =====================================
       3. NEXT WORSHIP SERVICE
       ===================================== */

    function getServiceSchedule() {

        const now = new Date();

        const parts = getCentralParts(now);

        const date = new Date(Date.UTC(

            parts.year,
            parts.month - 1,
            parts.day

        ));

        const daysUntilSunday = (

            config.serviceDay -
            date.getUTCDay() + 7

        ) % 7;

        date.setUTCDate(
            date.getUTCDate() + daysUntilSunday
        );

        function serviceTime(hour) {

            return churchTimeToUTC(

                date.getUTCFullYear(),
                date.getUTCMonth() + 1,
                date.getUTCDate(),
                hour

            );

        }

        let start = serviceTime(config.startHour);
        let end = serviceTime(config.endHour);

        if (now >= start && now < end) {

            return {
                inProgress: true,
                start,
                end
            };

        }

        if (now >= end) {

            date.setUTCDate(
                date.getUTCDate() + 7
            );

            start = serviceTime(config.startHour);
            end = serviceTime(config.endHour);

        }

        return {
            inProgress: false,
            start,
            end
        };

    }


    /* =====================================
       4. SERVICE STATUS AND COUNTDOWN
       ===================================== */

    function updateServiceStatus() {
        if (currentLive()) {
            status.dataset.status = "live";
            statusText.textContent = yt("live", "Live broadcast detected on YouTube");
            return;
        }

        const schedule = getServiceSchedule();

        if (schedule.inProgress) {

            status.dataset.status = "service-time";

            statusText.textContent =
                t("service_hours", "Scheduled worship hours — check YouTube for live availability.");

            return;

        }

        const remaining = Math.max(

            0,

            schedule.start.getTime() - Date.now()

        );

        const totalMinutes = Math.ceil(
            remaining / 60000
        );

        const days = Math.floor(
            totalMinutes / 1440
        );

        const hours = Math.floor(
            (totalMinutes % 1440) / 60
        );

        const minutes = totalMinutes % 60;

        status.dataset.status = "scheduled";

        statusText.textContent =

            fill(t("countdown", "Next Sunday worship in {days}d {hours}h {minutes}m"), {days, hours, minutes});

    }


    /* =====================================
       5. YOUTUBE VIDEO PLAYER
       ===================================== */

    function loadPlayer() {

        if (!player || !placeholder || !template) return;

        const validVideoId =
            /^[A-Za-z0-9_-]{11}$/.test(config.videoId);

        if (!validVideoId) {

            player.hidden = true;
            placeholder.hidden = false;

            if (refreshButton) {
                refreshButton.hidden = true;
            }

            return;

        }

        const content = template.content.cloneNode(true);

        const iframe = content.querySelector("iframe");

        if (!iframe) return;
        iframe.title = t("player_title", "Body of Christ Church Live Worship Service");

        iframe.src =
            `https://www.youtube.com/embed/${config.videoId}`;

        player.replaceChildren(content);

        player.hidden = false;
        placeholder.hidden = true;

        if (refreshButton) {
            refreshButton.hidden = false;
        }

    }

    refreshButton?.addEventListener("click", () => {

        renderYouTube(true);

        if (message) {
            showFeedback("player_refreshed", "Player refreshed. If playback is unavailable, open YouTube directly.");
        }

    });


    /* =====================================
       6. SHARE LIVESTREAM
       ===================================== */

    async function shareLivestream() {

        const shareData = {

            title: window.churchI18n?.t("common.church_name", "Body of Christ Church") ?? "Body of Christ Church",

            text: t("share_text", "Join us for Sunday worship."),

            url: liveURL

        };

        try {

            if (navigator.share) {

                await navigator.share(shareData);

            } else if (navigator.clipboard) {

                await navigator.clipboard.writeText(liveURL);

                if (message) {
                    showFeedback("link_copied", "Livestream link copied to clipboard.");
                }

            } else {

                throw new Error("Sharing unavailable");

            }

        } catch (error) {

            if (error.name === "AbortError") return;

            if (message) {
                showFeedback("share_link", "Share this link: {url}", {url: liveURL});
            }

        }

    }

    if (shareButton) {

        shareButton.hidden = false;

        shareButton.addEventListener(
            "click",
            shareLivestream
        );

    }


    /* =====================================
       7. INITIALIZE
       ===================================== */

    updateServiceStatus();

    document.addEventListener("church-language-changed", () => {
        renderYouTube();
        if (playerFeedback) showFeedback(playerFeedback.key, playerFeedback.fallback, playerFeedback.values);
        const iframe = player?.querySelector("iframe");
        if (iframe) iframe.title = t("player_title", "Body of Christ Church Live Worship Service");
    });

    setInterval(updateServiceStatus, 1000);
    // If the published snapshot ages out, stop claiming it is live.
    setInterval(renderYouTube, 60000);
    setInterval(refreshYouTube, 5 * 60000);
    document.addEventListener("visibilitychange", () => {
        if (!document.hidden) refreshYouTube();
    });
    loadPlayer();
    refreshYouTube();

});
