-- BOUNTY Dark Glass HUD — API 0.4+
-- A small monochrome speed card. It stays out of the original health/money HUD.
local shown = settings.get("show")
local speed = 0

settings.register{
  key = "opacity",
  label = "Glass opacity",
  type = "number",
  min = 100,
  max = 230,
  step = 10,
  default = 185,
  help = "Opacity of the dark translucent card."
}

events.on("on_setting_changed", function(key, value)
  if key == "show" then shown = value end
end)

events.on("frame", function()
  if not shown then
    speed = 0
    return
  end

  local car = player.vehicle()
  if not car then
    speed = 0
    return
  end

  local target = math.max(0, vehicle.speed(car) * 3.6)
  speed = speed + (target - speed) * 0.22

  local k = settings.get("size") / 100
  local opacity = settings.get("opacity")
  local value = math.floor(speed + 0.5)

  -- Coordinates follow the game's HUD safe-area settings and phone cutouts.
  hud.rect(620 - 154 * k, 428 - 66 * k, 154 * k, 66 * k,
           {5, 5, 5, opacity}, {round = 9, anchor = "right"})
  hud.rect(620 - 154 * k, 428 - 66 * k, 154 * k, 2 * k,
           {189, 189, 189, 70}, {round = 2, anchor = "right"})
  hud.text(606, 428 - 59 * k, "BOUNTY", 10 * k, 0xBDBDBD,
           {align = "right", anchor = "right"})
  hud.text(606, 428 - 53 * k, string.format("%03d", value), 29 * k, 0xFFFFFF,
           {align = "right", anchor = "right"})
  hud.text(606, 428 - 23 * k, "KM/H", 10 * k, 0xBDBDBD,
           {align = "right", anchor = "right"})
end)
