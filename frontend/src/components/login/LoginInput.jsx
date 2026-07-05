export default function LoginInput({
  label,
  icon,
  type = "text",
  placeholder,
  value,
  onChange,
  required = true,
  rightSlot,
}) {
  return (
    <div className="login-field">
      {label && <label className="login-field-label">{label}</label>}

      <div className="login-input">
        {icon && <span className="login-input-icon">{icon}</span>}

        <input
          type={type}
          placeholder={placeholder}
          value={value}
          onChange={onChange}
          required={required}
        />

        {rightSlot}
      </div>
    </div>
  );
}