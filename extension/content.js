// ==========================================================
// SMART JOB ASSISTANT V2
// CONTENT.JS - PART 1
// Initialization + Job Detection + Backend Analysis
// ==========================================================

console.log("🚀 Smart Job Assistant V2 Loaded");
console.log("Website:", window.location.hostname);

// ==========================================================
// CONFIG
// ==========================================================

const API_URL = "http://127.0.0.1:8000";

let analyzedJobs = new Set();
let analysisCache = new Map();

let observerStarted = false;

// ==========================================================
// SITE DETECTION
// ==========================================================

function getSite() {

    const host = window.location.hostname;

    if (host.includes("naukri"))
        return "naukri";

    if (host.includes("linkedin"))
        return "linkedin";

    if (host.includes("indeed"))
        return "indeed";

    return "unknown";
}

const SITE = getSite();

console.log("Detected Site:", SITE);

// ==========================================================
// JOB DETAILS PAGE
// ==========================================================

function isJobDetailsPage() {

    return (

        window.location.pathname.includes("job-listings") ||

        window.location.href.includes("/job-listings/")

    );

}

// ==========================================================
// GET ALL JOB CARDS
// ==========================================================

function getJobCards() {

    switch (SITE) {

        case "naukri":

            return document.querySelectorAll("[data-job-id]");

        case "linkedin":

            return document.querySelectorAll(
                ".jobs-search-results__list-item"
            );

        case "indeed":

            return document.querySelectorAll(
                '[data-testid="slider_item"]'
            );

        default:

            return [];
    }

}

// ==========================================================
// TITLE
// ==========================================================

function getJobTitle(job) {

    const selectors = [

        "h2",

        "h3",

        ".title",

        "a.title",

        ".jobTupleHeader a",

        "a"

    ];

    for (const selector of selectors) {

        const el = job.querySelector(selector);

        if (el && el.innerText.trim()) {

            return el.innerText.trim();

        }

    }

    return "";

}

// ==========================================================
// COMPANY
// ==========================================================

function getCompany(job) {

    const selectors = [

        ".comp-name",

        ".companyName",

        ".jobcard_company_name",

        ".base-search-card__subtitle"

    ];

    for (const selector of selectors) {

        const el = job.querySelector(selector);

        if (el && el.innerText.trim()) {

            return el.innerText.trim();

        }

    }

    return "";

}

// ==========================================================
// LOCATION
// ==========================================================

function getLocation(job) {

    const selectors = [

        ".locWdth",

        ".location",

        ".job-location",

        ".job-search-card__location"

    ];

    for (const selector of selectors) {

        const el = job.querySelector(selector);

        if (el && el.innerText.trim()) {

            return el.innerText.trim();

        }

    }

    return "";

}

// ==========================================================
// EXPERIENCE
// ==========================================================

function getExperience(job) {

    const text = job.innerText;

    const match = text.match(

        /(\d+)\s*[-to]+\s*(\d+)\s*years?/i

    );

    return match ? match[0] : "";

}

// ==========================================================
// SALARY
// ==========================================================

function getSalary(job) {

    const text = job.innerText;

    const salary = text.match(

        /₹?.*LPA|₹?.*CTC|₹.*month/i

    );

    return salary ? salary[0] : "";

}

// ==========================================================
// DESCRIPTION
// ==========================================================

function getDescription(job) {

    return job.innerText || "";

}

// ==========================================================
// UNIQUE ID
// ==========================================================

function getJobId(job) {

    return (

        job.getAttribute("data-job-id") ||

        getJobTitle(job) +

        getCompany(job)

    );

}

// ==========================================================
// DUPLICATE CHECK
// ==========================================================

function alreadyAnalyzed(job) {

    const id = getJobId(job);

    if (analyzedJobs.has(id))

        return true;

    analyzedJobs.add(id);

    return false;

}

// ==========================================================
// CACHE
// ==========================================================

function saveCache(jobId, data) {

    analysisCache.set(jobId, data);

}

function loadCache(jobId) {

    return analysisCache.get(jobId);

}

// ==========================================================
// START ANALYSIS
// ==========================================================

function startAnalysis() {

    chrome.storage.local.get(

        ["resumeSkills"],

        function(result) {

            const skills = result.resumeSkills || [];

            if (skills.length === 0) {

                console.log("Resume not uploaded");

                return;

            }

            analyzeJobs(skills);

        }

    );

}

// ==========================================================
// ANALYZE ALL JOBS
// ==========================================================

async function analyzeJobs(resumeSkills) {

    const jobs = getJobCards();

    console.log("Jobs Found:", jobs.length);

    for (const job of jobs) {

        if (alreadyAnalyzed(job))

            continue;

        analyzeSingleJob(job, resumeSkills);

    }

}

// ==========================================================
// ANALYZE SINGLE JOB
// ==========================================================

async function analyzeSingleJob(job, resumeSkills) {

    const title = getJobTitle(job);

    const company = getCompany(job);

    const location = getLocation(job);

    const experience = getExperience(job);

    const salary = getSalary(job);

    const description = getDescription(job);

    const jobId = getJobId(job);

    const cached = loadCache(jobId);

    if (cached) {

        processRecommendation(

            job,

            cached,

            {

                title,

                company,

                location,

                experience,

                salary

            }

        );

        return;

    }

    try {

        const response = await fetch(

            API_URL + "/analyze",

            {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    title,

                    company,

                    location,

                    experience,

                    salary,

                    description,

                    resume_skills: resumeSkills

                })

            }

        );

        const data = await response.json();

        console.log("AI RESULT:", data);

        saveCache(jobId, data);

        processRecommendation(

            job,

            data,

            {

                title,

                company,

                location,

                experience,

                salary

            }

        );

    }

    catch (err) {

        console.error("Backend Error:", err);

    }

}

// ==========================================================
// OBSERVER
// ==========================================================

function startObserver() {

    if (observerStarted)

        return;

    observerStarted = true;

    const observer = new MutationObserver(() => {

        startAnalysis();

    });

    observer.observe(

        document.body,

        {

            childList: true,

            subtree: true

        }

    );

    console.log("Observer Started");

}

// ==========================================================
// INITIALIZATION
// ==========================================================

window.addEventListener("load", () => {

    setTimeout(() => {

        startAnalysis();

        startObserver();

    }, 3000);

});
// ==========================================================
// PART 2
// RECOMMENDATION UI
// ==========================================================

function processRecommendation(job, data, info) {

    // Remove old badge if exists
    job.querySelectorAll(".smart-job-badge").forEach(e => e.remove());

    // Hide experienced jobs
    if (!data.fresher_friendly || data.match_score < 60) {

        job.style.opacity = "0.55";
        job.style.filter = "grayscale(70%)";

    } else {

        job.style.opacity = "1";
        job.style.filter = "none";

    }

    //--------------------------------------------------------
    // Colors
    //--------------------------------------------------------

    let borderColor;
    let bgColor;
    let badgeColor;

    if (data.match_score >= 90) {

        borderColor = "#16a34a";
        bgColor = "#ecfdf5";
        badgeColor = "linear-gradient(135deg,#16a34a,#22c55e)";

    }
    else if (data.match_score >= 80) {

        borderColor = "#2563eb";
        bgColor = "#eff6ff";
        badgeColor = "linear-gradient(135deg,#2563eb,#3b82f6)";

    }
    else if (data.match_score >= 70) {

        borderColor = "#d97706";
        bgColor = "#fffbeb";
        badgeColor = "linear-gradient(135deg,#d97706,#f59e0b)";

    }
    else {

        borderColor = "#dc2626";
        bgColor = "#fef2f2";
        badgeColor = "linear-gradient(135deg,#dc2626,#ef4444)";
    }

    //--------------------------------------------------------

    job.style.position = "relative";
    job.style.borderLeft = `5px solid ${borderColor}`;
    job.style.background = bgColor;
    job.style.borderRadius = "12px";
    job.style.transition = ".3s";
    job.style.boxShadow = "0 8px 20px rgba(0,0,0,.08)";

    job.onmouseenter = () => {

        job.style.transform = "translateY(-4px)";

    }

    job.onmouseleave = () => {

        job.style.transform = "translateY(0px)";

    }

    createRecommendationBadge(

        job,
        data,
        info,
        badgeColor

    );

}

// ==========================================================
// CREATE BADGE
// ==========================================================

function createRecommendationBadge(

    job,
    data,
    info,
    badgeColor

) {

    const badge = document.createElement("div");

    badge.className = "smart-job-badge";

    //------------------------------------------------------

    let recommendation = "Average Match";

    if (data.match_score >= 90)

        recommendation = "🔥 Highly Recommended";

    else if (data.match_score >= 75)

        recommendation = "⭐ Recommended";

    else if (data.match_score >= 60)

        recommendation = "👍 Good Match";

    //------------------------------------------------------

    badge.innerHTML = `

<div style="text-align:center;">

<div style="
font-size:34px;
font-weight:bold;
margin-bottom:8px;
">

${data.match_score}%

</div>

<div style="
font-size:15px;
font-weight:bold;
margin-bottom:8px;
">

${recommendation}

</div>

<div style="font-size:12px;margin-bottom:5px;">

📊 ${data.difficulty}

</div>

<div style="font-size:12px;">

${data.fresher_friendly ? "🟢 Fresher Friendly" : "🔴 Experienced"}

</div>

<button
class="smart-view-btn"
style="

margin-top:12px;
width:100%;
padding:8px;
border:none;
border-radius:8px;
background:white;
cursor:pointer;
font-weight:bold;
font-size:12px;

">

View Details

</button>

</div>

`;

    //------------------------------------------------------

    badge.style.position = "absolute";
    badge.style.top = "15px";
    badge.style.right = "15px";

    badge.style.width = "240px";

    badge.style.padding = "15px";

    badge.style.borderRadius = "18px";

    badge.style.background = badgeColor;

    badge.style.color = "white";

    badge.style.fontFamily = "Arial";

    badge.style.boxShadow =

        "0 12px 30px rgba(0,0,0,.25)";

    badge.style.zIndex = "99999";

    badge.style.opacity = "0";

    badge.style.transform = "translateY(20px) scale(.95)";

    badge.style.transition = ".4s";

    //------------------------------------------------------

    job.appendChild(badge);

    setTimeout(() => {

        badge.style.opacity = "1";
        badge.style.transform = "translateY(0px) scale(1)";

    }, 100);

    //------------------------------------------------------

    badge.querySelector(".smart-view-btn")

        .addEventListener("click", function(e) {

            e.preventDefault();
            e.stopPropagation();

            openJobDetailsPanel(data);

        });

}
// ==========================================================
// PART 3
// RIGHT SIDE JOB DETAILS PANEL
// ==========================================================

function openJobDetailsPanel(data) {

    // Remove old panel if already open
    const oldPanel = document.getElementById("smart-details-panel");

    if (oldPanel) {

        oldPanel.remove();

    }

    //---------------------------------------------------------

    const panel = document.createElement("div");

    panel.id = "smart-details-panel";

    panel.innerHTML = `

<div style="
background:linear-gradient(135deg,#2563eb,#4f46e5);
padding:20px;
color:white;
border-radius:0 0 20px 20px;
">

<h2 style="
margin:0;
font-size:26px;
">
🤖 AI Job Analysis
</h2>

<div style="
font-size:55px;
font-weight:bold;
margin-top:15px;
text-align:center;
">
${data.match_score}%
</div>

<div style="
text-align:center;
font-size:22px;
font-weight:bold;
margin-top:5px;
">
${data.recommendation}
</div>

</div>

<div style="padding:18px;">

<div class="info-card">
🏢 <b>Company</b><br>
${data.company || "Unknown"}
</div>

<div class="info-card">
📍 <b>Location</b><br>
${data.location || "Unknown"}
</div>

<div class="info-card">
💼 <b>Experience</b><br>
${data.experience_required || "Not Mentioned"}
</div>

<div class="info-card">
💰 <b>Salary</b><br>
${data.salary || "Not Available"}
</div>

<hr>

<h3>✅ Matched Skills</h3>

<div class="skill-container">

${data.matched_skills.length ?

data.matched_skills.map(skill=>`

<span class="green-skill">

${skill}

</span>

`).join("")

:

"<span>No Skills</span>"

}

</div>

<hr>

<h3>❌ Missing Skills</h3>

<div class="skill-container">

${data.missing_skills.length ?

data.missing_skills.map(skill=>`

<span class="red-skill">

${skill}

</span>

`).join("")

:

"<span>No Major Skill Gaps</span>"

}

</div>

<hr>

<h3>💡 AI Insights</h3>

<ul>

${data.ai_insights.map(i=>`<li>${i}</li>`).join("")}

</ul>

<hr>

<h3>🎯 Apply Confidence</h3>

<div style="
font-size:40px;
font-weight:bold;
color:#2563eb;
text-align:center;
">

${data.apply_confidence}%

</div>

</div>

<style>

.info-card{

background:#f8fafc;

padding:12px;

margin:10px 0;

border-radius:12px;

box-shadow:0 2px 10px rgba(0,0,0,.08);

}

.skill-container{

display:flex;

flex-wrap:wrap;

gap:8px;

}

.green-skill{

background:#dcfce7;

color:#166534;

padding:6px 12px;

border-radius:20px;

font-weight:bold;

}

.red-skill{

background:#fee2e2;

color:#b91c1c;

padding:6px 12px;

border-radius:20px;

font-weight:bold;

}

</style>

`;
//----------------------------------------------------
// PANEL STYLE
//----------------------------------------------------

panel.style.position = "fixed";
panel.style.top = "0";
panel.style.right = "0";
panel.style.width = "420px";
panel.style.height = "100vh";
panel.style.background = "#ffffff";
panel.style.zIndex = "99999999";
panel.style.overflowY = "auto";
panel.style.boxShadow = "-8px 0 25px rgba(0,0,0,.25)";
panel.style.transition = ".3s";
panel.style.fontFamily = "Arial";

//----------------------------------------------------
// CLOSE BUTTON
//----------------------------------------------------

const closeBtn = document.createElement("button");

closeBtn.innerHTML = "✖";

closeBtn.style.position = "absolute";
closeBtn.style.top = "15px";
closeBtn.style.right = "15px";
closeBtn.style.width = "35px";
closeBtn.style.height = "35px";
closeBtn.style.border = "none";
closeBtn.style.borderRadius = "50%";
closeBtn.style.background = "#ef4444";
closeBtn.style.color = "white";
closeBtn.style.fontSize = "18px";
closeBtn.style.cursor = "pointer";

closeBtn.onclick = () => {

    panel.remove();

};

panel.appendChild(closeBtn);

//----------------------------------------------------
// SHOW PANEL
//----------------------------------------------------

document.body.appendChild(panel);
// ==========================================================
// PART 4
// FINAL UTILITIES & INITIALIZATION
// ==========================================================


// ==========================================================
// CLEAR ALL BADGES
// ==========================================================

function clearBadges() {

    document

        .querySelectorAll(".smart-job-badge")

        .forEach(e => e.remove());

}


// ==========================================================
// LOADING BADGE
// ==========================================================

function showLoading(job) {

    removeLoading(job);

    const loader = document.createElement("div");

    loader.className = "smart-job-loading";

    loader.innerHTML = "🤖 AI Analyzing...";

    loader.style.position = "absolute";

    loader.style.top = "10px";

    loader.style.right = "10px";

    loader.style.padding = "8px 14px";

    loader.style.background = "#2563eb";

    loader.style.color = "white";

    loader.style.fontSize = "11px";

    loader.style.fontWeight = "bold";

    loader.style.borderRadius = "12px";

    loader.style.zIndex = "999999";

    loader.style.boxShadow = "0 6px 15px rgba(0,0,0,.2)";

    job.style.position = "relative";

    job.appendChild(loader);

}


// ==========================================================
// REMOVE LOADING
// ==========================================================

function removeLoading(job) {

    job

        .querySelectorAll(".smart-job-loading")

        .forEach(e => e.remove());

}


// ==========================================================
// REANALYZE
// ==========================================================

chrome.runtime.onMessage.addListener(

(request) => {

    if (request.action !== "reanalyze")

        return;

    console.log("Reanalyzing Jobs...");

    analyzedJobs.clear();

    analysisCache.clear();

    clearBadges();

    chrome.storage.local.get(

        ["resumeSkills"],

        function(result) {

            const skills = result.resumeSkills || [];

            if (skills.length)

                analyzeJobs(skills);

        }

    );

});


// ==========================================================
// AUTO ANALYZE NEW JOBS
// ==========================================================

const mutationObserver = new MutationObserver(() => {

    chrome.storage.local.get(

        ["resumeSkills"],

        function(result) {

            const skills = result.resumeSkills || [];

            if (!skills.length)

                return;

            analyzeJobs(skills);

        }

    );

});

mutationObserver.observe(

    document.body,

    {

        childList: true,

        subtree: true

    }

);


// ==========================================================
// AUTO REFRESH
// ==========================================================

setInterval(() => {

    chrome.storage.local.get(

        ["resumeSkills"],

        function(result) {

            const skills = result.resumeSkills || [];

            if (!skills.length)

                return;

            analyzeJobs(skills);

        }

    );

}, 10000);


// ==========================================================
// PAGE LOAD
// ==========================================================

window.addEventListener(

    "load",

    () => {

        console.log("Smart Job Assistant Ready");

        setTimeout(() => {

            startAnalysis();

            startObserver();

        }, 3000);

    }

)
};