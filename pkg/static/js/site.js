const navToggle = document.querySelector("[data-collapse-toggle]");

if (navToggle) {
  const navId = navToggle.getAttribute("aria-controls");
  const navigation = navId ? document.getElementById(navId) : null;

  if (navigation) {
    navToggle.addEventListener("click", () => {
      const isExpanded = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", String(!isExpanded));
      navigation.classList.toggle("hidden", isExpanded);
    });

    navigation.addEventListener("click", (event) => {
      if (
        event.target instanceof Element
        && event.target.closest("a")
        && window.matchMedia("(max-width: 720px)").matches
      ) {
        navToggle.setAttribute("aria-expanded", "false");
        navigation.classList.add("hidden");
      }
    });
  }
}

const flashMessages = [...document.querySelectorAll(".flash-message")];

if (flashMessages.length && window.Swal) {
  const text = flashMessages
    .map((message) => message.textContent.trim())
    .filter(Boolean)
    .join("\n");
  const hasError = flashMessages.some((message) => message.classList.contains("flash-error"));

  window.Swal.fire({
    icon: hasError ? "error" : "success",
    title: hasError ? "Please check this" : "All set",
    text,
    confirmButtonColor: "#2563eb",
    customClass: { popup: "wash2go-alert" },
  });
  document.querySelector(".flash-stack")?.remove();
}

document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", async (event) => {
    if (!window.Swal) return;
    event.preventDefault();
    const result = await window.Swal.fire({
      icon: "warning",
      title: form.dataset.confirmTitle || "Are you sure?",
      text: form.dataset.confirmText || "Please confirm this action.",
      showCancelButton: true,
      confirmButtonText: form.dataset.confirmButton || "Continue",
      cancelButtonText: "Go back",
      confirmButtonColor: "#2563eb",
      customClass: { popup: "wash2go-alert" },
    });
    if (result.isConfirmed) form.submit();
  });
});
