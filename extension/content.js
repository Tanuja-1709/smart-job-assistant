console.log("CONTENT SCRIPT RUNNING");
console.log("Current Site:", location.hostname);
function analyzeJobs(resumeSkills) {

    let jobs = [];

    // Naukri
    if (window.location.hostname.includes("naukri.com")) {
        jobs = document.querySelectorAll("[data-job-id]");
    }

    // Indeed
    else if (window.location.hostname.includes("indeed.com")) {
        jobs = document.querySelectorAll('[data-testid="slider_item"]');
    }

    // LinkedIn
    else if (window.location.hostname.includes("linkedin.com")) {
        jobs = document.querySelectorAll(".jobs-search-results__list-item");
    }

    console.log("Jobs Found:", jobs.length);

    console.log("Jobs Found:", jobs.length);
    console.log("Resume Skills:", resumeSkills);

    jobs.forEach(job => {

        if (job.querySelector(".smart-job-badge"))
            return;

        const text = job.innerText;

        fetch("http://127.0.0.1:8000/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                title: "Job",
                description: text,
                resume_skills: resumeSkills
            })
        })
        .then(res => res.json())
        .then(data => {

            console.log("API RESPONSE:", data);

            // Hide non-fresher jobs
            if (!data.fresher_friendly) {
                job.style.display = "none";
                return;
            }

            // Hide low match jobs
            if (data.match_score < 65) {
                job.style.display = "none";
                return;
            }

            const badge = document.createElement("div");
            badge.className = "smart-job-badge";

            // ======================
            // COLORS
            // ======================

            let color = "";
            let borderColor = "";
            let bgColor = "";

            if (data.match_score >= 85) {

                color =
                    "linear-gradient(135deg,#10b981,#059669)";

                borderColor = "#10b981";
                bgColor = "#ecfdf5";

            }
            else if (data.match_score >= 70) {

                color =
                    "linear-gradient(135deg,#3b82f6,#2563eb)";

                borderColor = "#2563eb";
                bgColor = "#eff6ff";

            }
            else if (data.match_score >= 50) {

                color =
                    "linear-gradient(135deg,#f59e0b,#d97706)";

                borderColor = "#f59e0b";
                bgColor = "#fffbeb";

            }
            else {

                color =
                    "linear-gradient(135deg,#ef4444,#dc2626)";

                borderColor = "#ef4444";
                bgColor = "#fef2f2";
            }

            // ======================
            // MISSING SKILLS
            // ======================

            const missingSkills =
                data.missing_skills &&
                data.missing_skills.length > 0
                    ? data.missing_skills
                        .slice(0, 3)
                        .join(", ")
                    : "None";

            // ======================
            // LABEL
            // ======================

            let recommendationLabel = "Low Match";

            if (data.match_score >= 85)
                recommendationLabel =
                    "🔥Highly Recommended";

            else if (data.match_score >= 70)
                recommendationLabel =
                    "⭐Recommended";

            else if (data.match_score >= 50)
                recommendationLabel =
                    "⚠ Average Match";

            // ======================
            // BADGE UI
            // ======================

            badge.innerHTML = `

            <div style="
            background:white;
            color:black;
            padding:3px 8px;
            border-radius:20px;
            display:inline-block;
            font-size:10px;
            font-weight:bold;
            margin-bottom:6px;">
                ${recommendationLabel}
            </div>

            <div style="
            font-size:18px;
            font-weight:700;
            margin-bottom:4px;">
                ${data.match_score}% Match
            </div>

            <div>
                ⭐ ${data.recommendation}
            </div>

            <div>
                ${data.fresher_friendly
                    ? "🟢 Fresher Friendly"
                    : "🔴 Experienced"}
            </div>

            <div>
                📊 Difficulty:
                ${data.difficulty}
            </div>

            <div style="
            margin-top:6px;
            font-size:10px;">
                🛠 Missing:
                ${missingSkills}
            </div>
            `;

            // ======================
            // BADGE STYLE
            // ======================

            badge.style.position = "absolute";
            badge.style.top = "10px";
            badge.style.right = "10px";

            badge.style.background = color;

            badge.style.color = "white";
            badge.style.padding = "12px";
            badge.style.borderRadius = "12px";
            badge.style.fontSize = "11px";
            badge.style.zIndex = "9999";
            badge.style.maxWidth = "190px";
            badge.style.lineHeight = "1.5";
            badge.style.boxShadow =
                "0 8px 20px rgba(0,0,0,.2)";

            // ======================
            // JOB CARD STYLE
            // ======================

            job.style.position = "relative";

            job.style.border =
                `3px solid ${borderColor}`;

            job.style.background =
                bgColor;

            job.style.borderRadius =
                "16px";

            job.style.transition =
                "all .3s ease";

            job.style.boxShadow =
                "0 6px 15px rgba(0,0,0,.08)";

            job.appendChild(badge);

        })
        .catch(err => {

            console.error(
                "Analyze Error:",
                err
            );

        });

    });
}

// ======================
// INITIAL ANALYSIS
// ======================

chrome.storage.local.get(
    ["resumeSkills"],
    function(result) {

        const resumeSkills =
            result.resumeSkills || [];

        if (resumeSkills.length === 0) {

            console.log(
                "No resume uploaded"
            );

            return;
        }

        setTimeout(() => {

            analyzeJobs(
                resumeSkills
            );

        }, 5000);
    }
);

// ======================
// REANALYZE
// ======================

chrome.runtime.onMessage.addListener(
    (request) => {

        if (
            request.action ===
            "reanalyze"
        ) {

            console.log(
                "Reanalyzing jobs..."
            );

            document
                .querySelectorAll(
                    ".smart-job-badge"
                )
                .forEach(e =>
                    e.remove()
                );

            chrome.storage.local.get(
                ["resumeSkills"],
                function(result) {

                    const resumeSkills =
                        result.resumeSkills || [];

                    analyzeJobs(
                        resumeSkills
                    );
                }
            );
        }
    }
);