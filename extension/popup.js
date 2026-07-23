let selectedFile = null;

document
.getElementById("resumeFile")
.addEventListener("change",(e)=>{

    selectedFile =
    e.target.files[0];

    document.getElementById(
        "fileName"
    ).innerText =
    selectedFile.name;
});

document
.getElementById("uploadBtn")
.addEventListener("click",async()=>{

    if(!selectedFile){
        alert("Select Resume");
        return;
    }

    const formData =
    new FormData();

    formData.append(
        "file",
        selectedFile
    );

    const response =
    await fetch(
        "http://127.0.0.1:8000/upload_resume",
        {
            method:"POST",
            body:formData
        }
    );

    const data =
    await response.json();

    chrome.storage.local.set({
        resumeSkills:data.skills
    });

    document.getElementById(
        "result"
    ).innerHTML = `
        <hr>
        Degree: ${data.profile.degree}<br>
        Experience: ${data.profile.experience}<br>
        Skills: ${data.skills.length}
    `;

    const [tab] =
    await chrome.tabs.query({
        active:true,
        currentWindow:true
    });

    chrome.tabs.sendMessage(
        tab.id,
        {
            action:"reanalyze"
        }
    );
});