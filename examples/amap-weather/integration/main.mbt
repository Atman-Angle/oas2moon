///|
fn arg_or(args : Array[String], index : Int32, fallback : String) -> String {
  if args.length() > index {
    args[index]
  } else {
    fallback
  }
}

///|
async fn weather(
  client : @sdk.Client,
  city : String,
  extensions : String,
) -> @sdk.WeatherResponse {
  let response = client.get_weather_info(city, extensions~, output="JSON") catch {
    err => abort(@debug.to_string(err))
  }
  guard response.status == "1" else {
    abort("Amap " + extensions + " failed: " + response.info)
  }
  response
}

///|
async fn main {
  let args = @env.args()
  let key = arg_or(args, 1, "")
  guard key != "" else { abort("AMAP_KEY is required.") }
  let city = arg_or(args, 2, "110101")
  let base_url = if args.length() > 3 { Some(args[3]) } else { None }
  let client = @sdk.Client::new(
    base_url?,
    api_key_name="key",
    api_key_value=key,
    api_key_location="query",
  )

  let live_response = weather(client, city, "base")
  guard live_response.lives is Some(lives) && lives.length() > 0 else {
    abort("expected at least one live weather record")
  }
  println("Amap API status: " + live_response.status)
  println("Amap API info: " + live_response.info)
  println("Live records: " + lives.length().to_string())
  for live in lives {
    println(
      "City: " +
      live.city +
      ", weather: " +
      live.weather +
      ", temperature: " +
      live.temperature,
    )
  }

  let forecast_response = weather(client, city, "all")
  guard forecast_response.forecasts is Some(forecasts) && forecasts.length() > 0 else {
    abort("expected at least one forecast city")
  }
  let forecast = forecasts[0]
  guard forecast.city != "" && forecast.casts.length() > 0 else {
    abort("expected a forecast city and at least one daily forecast")
  }
  let cast = forecast.casts[0]
  println(
    "Forecast: " +
    forecast.city +
    ", " +
    cast.date +
    ", " +
    cast.dayweather +
    "/" +
    cast.nightweather,
  )
}
