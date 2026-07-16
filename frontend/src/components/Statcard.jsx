function StatCard({
  title,
  value
}) {
  return (
    <div className="
      bg-slate-800
      rounded-2xl
      p-6
      shadow-lg
      hover:scale-105
      transition
    ">
      <h3 className="text-slate-400">
        {title}
      </h3>

      <p className="text-3xl font-bold mt-3">
        {value}
      </p>
    </div>
  );
}

export default StatCard;