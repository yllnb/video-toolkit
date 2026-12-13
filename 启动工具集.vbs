' 本地视频工具集启动器 - 无控制台窗口
Option Explicit
Dim shell, py, wdir, cmd, log, fso

Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

wdir = fso.GetParentFolderName(WScript.ScriptFullName)
py = wdir & "\venv\Scripts\python.exe"
log = wdir & "\logs\server.log"

If Not fso.FileExists(py) Then
    MsgBox "找不到 Python 虚拟环境:" & vbCrLf & py & vbCrLf & vbCrLf & _
           "请先按 README 执行: python -m venv venv 并安装依赖。", 16, "启动失败"
    WScript.Quit
End If

' 清理会干扰下载的代理环境变量
shell.Environment("PROCESS").Remove("HTTP_PROXY")
shell.Environment("PROCESS").Remove("http_proxy")
shell.Environment("PROCESS").Remove("HTTPS_PROXY")
shell.Environment("PROCESS").Remove("https_proxy")
shell.Environment("PROCESS").Remove("ALL_PROXY")
shell.Environment("PROCESS").Remove("all_proxy")

' 检测服务是否已运行
Dim alreadyRunning
alreadyRunning = False
On Error Resume Next
Dim http
Set http = CreateObject("MSXML2.XMLHTTP")
http.Open "GET", "http://127.0.0.1:8765/", False
http.Send
If http.Status = 200 Then alreadyRunning = True
Set http = Nothing
On Error GoTo 0

If Not alreadyRunning Then
    cmd = """" & py & """ app\server.py >> """ & log & """ 2>&1"
    shell.CurrentDirectory = wdir
    shell.Run cmd, 0, False
    WScript.Sleep 2500
End If

' 打开浏览器界面
shell.Run "http://127.0.0.1:8765/", 1, False
