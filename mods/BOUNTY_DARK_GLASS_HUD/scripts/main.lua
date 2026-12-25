-- BOUNTY Dark Glass HUD — API 0.4+
-- Separate status and vehicle-speed glass cards. No game files are replaced.
local showStats = settings.get("show_stats")
local showSpeed = settings.get("show_speed")
local speed = 0

settings.register{
  key = "opacity",
  label = "Glass opacity",
  type = "number",
  min = 100,
  max = 230,
  step = 10,
  default = 185,
  help = "Opacity of the dark translucent cards."
}

events.on("on_setting_changed", function(key, value)
  if key == "show_stats" then showStats = value end
  if key == "show_speed" then showSpeed = value end
end)

events.on("frame", function()
  local k = settings.get("scale") / 100
  local opacity = settings.get("opacity")

  if showStats then
    local hp = math.floor(math.max(0, math.min(100, player.health() or 0)) + 0.5)
    local armour = math.floor(math.max(0, math.min(100, player.armour() or 0)) + 0.5)
    local money = player.money() or 0
    local wanted = math.max(0, math.min(6, player.wanted() or 0))

    -- Upper-left safe area: keep the original GTA radar and health HUD clear.
    hud.rect(18, 18, 198 * k, 102 * k, {5, 5, 5, opacity}, {round = 9})
    hud.rect(18, 18, 198 * k, 2 * k, {189, 189, 189, 70}, {round = 2})
    hud.text(31, 25, "BOUNTY", 12 * k, 0xFFFFFF)
    hud.text(204, 25, string.format("$%d", money), 13 * k, 0xFFFFFF,
             {align = "right"})
    
    hud.text(31, 45, "HP", 9 * k, 0xBDBDBD)
    hud.rect(65, 47, 137 * k, 6 * k, {41, 41, 41, 220}, {round = 3})
    if hp > 0 then
      hud.rect(65, 47, 137 * k * hp / 100, 6 * k,
               {255, 255, 255, 230}, {round = 3})
    end

    hud.text(31, 65, "ARMOR", 9 * k, 0xBDBDBD)
    hud.rect(65, 67, 137 * k, 6 * k, {41, 41, 41, 220}, {round = 3})
    if armour > 0 then
      hud.rect(65, 67, 137 * k * armour / 100, 6 * k,
               {189, 189, 189, 230}, {round = 3})
    end

    hud.text(31, 87, string.format("WANTED  %d/6", wanted), 10 * k, 0xBDBDBD)
  end

  if not showSpeed then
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
  local value = math.floor(speed + 0.5)

  -- Bottom-right speed card, drawn only while driving.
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
