const form=document.getElementById("form");
const submit=document.getElementById("submit");
document.querySelectorAll(".quality input").forEach(input=>{
  input.addEventListener("change",()=>{
    document.querySelectorAll(".quality").forEach(el=>el.classList.remove("selected"));
    input.closest(".quality").classList.add("selected");
  });
});
const file=document.getElementById("video_file");
const fileLabel=document.querySelector(".filebox span");
file.addEventListener("change",()=>{if(file.files.length) fileLabel.textContent=file.files[0].name;});
form.addEventListener("submit",()=>{
  submit.disabled=true;submit.textContent="Processing video…";
});
