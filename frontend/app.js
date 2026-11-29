let currentSessionId = null;
let sse = null;
let selectedFile = null; // 新增：保存选中的文件

const $ = s => document.querySelector(s);
const $$ = s => document.querySelectorAll(s);

// 渲染一条用户消息到消息列表
function appendUserMessage(text) {
    const wrap = document.createElement("div");
    wrap.className = "msg user";
    wrap.innerText = text;
    $("#msg-list").appendChild(wrap);
    $("#msg-list").scrollTop = $("#msg-list").scrollHeight;
}

// 渲染agent消息
function appendAgentMessage(text) {
    const wrap = document.createElement("div");
    wrap.className = "msg agent";
    wrap.innerText = text;
    $("#msg-list").appendChild(wrap);
    $("#msg-list").scrollTop = $("#msg-list").scrollHeight;
}

// 加载会话列表
async function refreshSessionList(){
    const res = await fetch("/api/session/list");
    const sessions = await res.json();
    const wrap = $("#session-list");
    wrap.innerHTML = "";
    sessions.forEach(s=>{
        const div = document.createElement("div");
        div.className = "session-item" + (currentSessionId === s.id ? " active" : "");
        div.innerText = s.title;
        div.onclick = ()=>{
            currentSessionId = s.id;
            $("#current-title").innerText = s.title;
            loadMessages();
            refreshFileList();
            refreshSessionList();
        };
        wrap.appendChild(div);
    });
}

// 加载消息
async function loadMessages(){
    if(!currentSessionId) return;
    const res = await fetch(`/api/messages?session_id=${currentSessionId}`);
    const msgs = await res.json();
    const msgWrap = $("#msg-list");
    const logBox = $("#agent-log");
    msgWrap.innerHTML = "";
    logBox.innerText = "";
    msgs.forEach(m=>{
        const div = document.createElement("div");
        div.className = "msg " + m.role;
        div.innerText = m.content || m.log;
        msgWrap.appendChild(div);
        if(m.role === "agent"){
            logBox.innerText += m.log;
        }
    });
}

// 刷新文件列表
async function refreshFileList(){
    if(!currentSessionId) return;
    const res = await fetch(`/api/files/list?session_id=${currentSessionId}`);
    const files = await res.json();
    const fwrap = $("#file-list");
    fwrap.innerHTML = "";
    files.forEach(name=>{
        const div = document.createElement("div");
        div.className = "file-item";
        div.innerHTML = `<span>${name}</span> <a href="/api/files/download?session_id=${currentSessionId}&filename=${encodeURIComponent(name)}" target="_blank">下载</a>`;
        // 点击文件名：选中这个文件，用于AI分析
        div.querySelector("span").style.cursor="pointer";
        div.querySelector("span").onclick = ()=>{
            selectedFile = name;
            alert(`已选中文件：${name}，现在输入指令发给AI分析`);
        }
        fwrap.appendChild(div);
    });
}

// 新建会话
$("#new-session").onclick = async ()=>{
    const res = await fetch("/api/session/new", {method:"POST"});
    const data = await res.json();
    currentSessionId = data.session_id;
    $("#current-title").innerText = data.title;
    loadMessages();
    refreshFileList();
    refreshSessionList();
};

// 上传文件
$("#upload-btn").onclick = async ()=>{
    if(!currentSessionId) return alert("先选择会话");
    const fi = $("#file-input");
    if(!fi.files.length) return alert("选择文件");
    const fd = new FormData();
    fd.append("file", fi.files[0]);
    await fetch(`/api/files/upload?session_id=${currentSessionId}`, {method:"POST", body:fd});
    refreshFileList();
    fi.value = "";
};

// 发送prompt（核心改动：带上选中的文件名）
$("#send-btn").onclick = async ()=>{
    if(!currentSessionId) return alert("先选择会话");
    const inputEl = $("#prompt-input");
    let prompt = inputEl.value.trim();
    if(!prompt) return;

    appendUserMessage(prompt);
    inputEl.value = "";

    // 如果选中了文件，拼到url参数传给后端
    let url = `/api/agent/stream?session_id=${currentSessionId}&prompt=${encodeURIComponent(prompt)}`;
    if(selectedFile){
        url += `&filename=${encodeURIComponent(selectedFile)}`;
    }

    $("#agent-log").innerText += "\n==== 新任务开始 ====\n";
    if(sse) sse.close();
    sse = new EventSource(url);
    sse.onmessage = e=>{
        $("#agent-log").innerText += e.data;
        $("#agent-log").scrollTop = $("#agent-log").scrollHeight;
    };
    sse.onerror = ()=>{
        sse.close();
        sse = null;
    };
};

// 回车发送（Shift+Enter 换行）
$("#prompt-input").addEventListener("keydown", (e)=>{
    if(e.key === "Enter" && !e.shiftKey && !e.isComposing){
        e.preventDefault();
        $("#send-btn").click();
    }
});

// 初始化
refreshSessionList();
