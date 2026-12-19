package org.meilis.preview;

import android.app.*;
import android.content.*;
import android.content.pm.*;
import android.graphics.*;
import android.location.*;
import android.net.Uri;
import android.os.*;
import android.provider.*;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;

public class Main extends Activity {
    static {System.loadLibrary("screen");}
    static native void init(long sec,byte[] state);
    static native byte[] snapshot();
    static native int frame(long sec,int[] pixels);
    static native void tap(int a,int b,int x,int y);
    static native boolean back();
    static native void sun(int night,boolean activate);
    static native void photo(int[] buf,boolean on);
    static native String value(int id);
    static native int mail();
    static native long at(int id);
    SharedPreferences prefs;
    Screen display;
    Vault vault;
    boolean live;
    Location place;
    long lastMinute=-1;
    final String config="@CONFIG@";
    long time(){
        long now=System.currentTimeMillis();
        return (now+TimeZone.getDefault().getOffset(now))/1000;
    }
    void save(){prefs.edit().putString(config,Base64.getEncoder().encodeToString(snapshot())).apply();}
    public void onCreate(Bundle bundle){
        super.onCreate(bundle);
        prefs=getSharedPreferences("screen",0);
        init(time(),Base64.getDecoder().decode(prefs.getString(config,"")));
        File file=new File(getFilesDir(),config);
        if(file.exists())wall(BitmapFactory.decodeFile(file.toString()),false);
        vault=new Vault(this);
        display=new Screen();setContentView(display);
    }
    protected void onNewIntent(Intent i){
        super.onNewIntent(i);
        for(int n=0;n<5&&back();n++);
        display.reset();
    }
    protected void onResume(){super.onResume();live=true;refreshLocation(false);display.invalidate();}
    protected void onPause(){live=false;save();super.onPause();}
    public void onBackPressed(){
        if(display.z>1.01f){display.reset();return;}
        if(back()){save();display.invalidate();}
        else finishAndRemoveTask();
    }
    class Screen extends View {
        final Bitmap bmp=Bitmap.createBitmap(480,800,Bitmap.Config.ARGB_8888);
        final int[] colors=new int[384000];
        final Paint paint=new Paint(Paint.FILTER_BITMAP_FLAG);
        float z=1,dx,dy,prevX,prevY;
        int a,b;boolean multi;
        float scale(){return Math.min(getWidth()/480f,getHeight()/800f)*z;}
        float ox(){return getWidth()/2f-240*scale()+dx;}
        float oy(){return getHeight()/2f-400*scale()+dy;}
        void reset(){z=1;dx=dy=0;invalidate();}
        final ScaleGestureDetector detector;
        Screen(){
            super(Main.this);
            detector=new ScaleGestureDetector(Main.this,new ScaleGestureDetector.SimpleOnScaleGestureListener(){
                public boolean onScaleBegin(ScaleGestureDetector d){prevX=d.getFocusX();prevY=d.getFocusY();return true;}
                public boolean onScale(ScaleGestureDetector d){
                    float before=z;z=Math.min(12,Math.max(1,z*d.getScaleFactor()));
                    float x=d.getFocusX(),y=d.getFocusY();
                    dx=x-getWidth()/2f-(prevX-getWidth()/2f-dx)*z/before;
                    dy=y-getHeight()/2f-(prevY-getHeight()/2f-dy)*z/before;
                    prevX=x;prevY=y;
                    float mx=Math.max(0,240*scale()-getWidth()/2f),my=Math.max(0,400*scale()-getHeight()/2f);
                    dx=Math.max(-mx,Math.min(mx,dx));dy=Math.max(-my,Math.min(my,dy));
                    invalidate();return true;
                }
            });
            detector.setQuickScaleEnabled(false);
            setContentDescription("Экран MEILIS. Масштаб и перемещение двумя пальцами.");
        }
        protected void onDraw(Canvas c){
            if(live&&time()/60!=lastMinute){lastMinute=time()/60;if(place!=null)solar(false);}
            if(frame(time(),colors)!=0)bmp.setPixels(colors,0,480,0,0,480,800);
            c.drawColor(colors[0]);c.drawBitmap(bmp,null,new RectF(ox(),oy(),ox()+480*scale(),oy()+800*scale()),paint);
            int cmd=mail();if(cmd!=0)post(()->service(cmd));
            if(live)postInvalidateDelayed(50);
        }
        public boolean onTouchEvent(MotionEvent event){
            if(prefs.getBoolean("zoom",true))detector.onTouchEvent(event);
            int x=(int)Math.floor((event.getX()-ox())/scale()),y=(int)Math.floor((event.getY()-oy())/scale());
            boolean inside=x>=0&&y>=0&&x<480&&y<800;
            if(event.getActionMasked()==0){a=x;b=y;multi=!inside;}
            if(event.getPointerCount()>1)multi=true;
            if(event.getActionMasked()==1&&inside&&!multi){
                tap(a,b,x,y);save();int cmd=mail();if(cmd!=0)service(cmd);
                if(z>1&&Math.abs(a-x)+Math.abs(b-y)<5)reset();
                invalidate();
            }return true;
        }
    }
    void message(String s){new AlertDialog.Builder(this).setMessage(s).setPositiveButton("Понятно",null).show();}
    void menu(String title,String[] labels,java.util.function.IntConsumer fn){
        new AlertDialog.Builder(this).setTitle(title).setItems(labels,(d,i)->fn.accept(i)).setNegativeButton("Назад",null).show();
    }
    void open(Intent i){
        try{startActivity(i);}catch(Exception e){message("На телефоне нет доступного приложения для этого действия.");}
    }
    boolean has(String feature){return getPackageManager().hasSystemFeature(feature);}
    void settings(LinkedHashMap<String,String> actions){
        menu("Настройки Android",actions.keySet().toArray(new String[0]),i->open(new Intent(new ArrayList<>(actions.values()).get(i))));
    }
    void service(int n){
        LinkedHashMap<String,String> actions=new LinkedHashMap<>();
        switch(n){
        case 1:
            Intent own=getPackageManager().getLaunchIntentForPackage("com.example.mybrowser");
            if(own!=null)open(own);else url(false);
            break;
        case 2:vault.media();break;
        case 3:
            android.media.Ringtone r=android.media.RingtoneManager.getRingtone(this,Settings.System.DEFAULT_NOTIFICATION_URI);
            if(r!=null){r.play();display.postDelayed(()->r.stop(),2500);}break;
        case 4:open(new Intent(Intent.ACTION_DIAL,Uri.fromParts("tel",value(0),null)));break;
        case 5:open(new Intent(Intent.ACTION_SENDTO,Uri.fromParts("smsto",value(0),null)).putExtra("sms_body",value(1)));break;
        case 10:
            if(has(PackageManager.FEATURE_WIFI))actions.put("Wi-Fi",Settings.ACTION_WIFI_SETTINGS);
            if(has(PackageManager.FEATURE_BLUETOOTH))actions.put("Bluetooth",Settings.ACTION_BLUETOOTH_SETTINGS);
            if(has(PackageManager.FEATURE_TELEPHONY))actions.put("Мобильная сеть",Settings.ACTION_WIRELESS_SETTINGS);
            actions.put("Все настройки",Settings.ACTION_SETTINGS);settings(actions);break;
        case 11:
            actions.put("Громкость и сигналы",Settings.ACTION_SOUND_SETTINGS);
            actions.put("Уведомления приложений",Settings.ACTION_MANAGE_APPLICATIONS_SETTINGS);settings(actions);break;
        case 12:hardware();break;
        case 13:security();break;
        case 14:vault.pick("image/*",14);break;
        case 15:
            menu("Автоматическая тема",new String[]{"По солнцу · приблизительная геопозиция","По часам · 07:00–20:00"},i->{
                prefs.edit().putBoolean("solar",i==0).apply();
                if(i==0&&!permission())requestPermissions(new String[]{"android.permission.ACCESS_COARSE_LOCATION"},15);
                else refreshLocation(true);
            });break;
        case 16:store();break;
        case 17:open(new Intent(AlarmClock.ACTION_SET_ALARM).putExtra(AlarmClock.EXTRA_HOUR,(int)at(0)/60).putExtra(AlarmClock.EXTRA_MINUTES,(int)at(0)%60));break;
        case 18:
            long t=java.time.LocalDateTime.ofEpochSecond(at(1)*60,0,java.time.ZoneOffset.UTC).atZone(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli();
            open(new Intent(Intent.ACTION_INSERT,CalendarContract.Events.CONTENT_URI).putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME,t).putExtra(CalendarContract.Events.TITLE,value(2)));break;
        case 19:vault.defender();break;
        case 20:
            boolean enabled=prefs.getBoolean("zoom",true);
            menu("Масштаб и управление",new String[]{enabled?"Отключить увеличение жестом":"Включить увеличение жестом","Сделать MEILIS главным экраном","Системные настройки экрана"},i->{
                if(i==0){prefs.edit().putBoolean("zoom",!enabled).apply();display.reset();}
                else open(new Intent(i==1?Settings.ACTION_HOME_SETTINGS:Settings.ACTION_DISPLAY_SETTINGS));
            });break;
        }
    }
    void security(){
        KeyguardManager key=getSystemService(KeyguardManager.class);
        String msg=key.isDeviceSecure()?"Блокировка устройства настроена.":"Устройство без защищённой блокировки.";
        if(has(PackageManager.FEATURE_FINGERPRINT))msg+="\nЕсть датчик отпечатков.";
        if(has("android.hardware.biometrics.face"))msg+="\nЕсть распознавание лица.";
        new AlertDialog.Builder(this).setTitle("Защита телефона").setMessage(msg+"\nСпособы разблокировки, PIN и пароль настраиваются в Android. MEILIS не получает эти данные.")
            .setPositiveButton("Настроить",(d,i)->open(new Intent(Settings.ACTION_SECURITY_SETTINGS))).setNegativeButton("Назад",null).show();
    }
    void hardware(){
        StringBuilder s=new StringBuilder(Build.MODEL+" · Android "+Build.VERSION.RELEASE+"\n"+Build.SUPPORTED_ABIS[0]);
        android.util.DisplayMetrics m=getResources().getDisplayMetrics();s.append("\nЭкран "+m.widthPixels+" × "+m.heightPixels);
        ActivityManager.MemoryInfo memory=new ActivityManager.MemoryInfo();getSystemService(ActivityManager.class).getMemoryInfo(memory);
        s.append("\nПамять "+memory.totalMem/1048576+" МБ");
        try{
            android.hardware.camera2.CameraManager cm=getSystemService(android.hardware.camera2.CameraManager.class);
            for(String id:cm.getCameraIdList()){
                android.hardware.camera2.params.StreamConfigurationMap map=cm.getCameraCharacteristics(id).get(android.hardware.camera2.CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP);
                if(map==null)continue;
                s.append("\n\nКамера "+id+" · JPEG");
                android.util.Size[] sizes=map.getOutputSizes(ImageFormat.JPEG);
                if(sizes!=null)for(android.util.Size size:sizes)s.append("   "+size);
            }
        }catch(Exception ignored){}
        message(s+"\n\nФормат записи, качество и доступные режимы съёмки выбираются в камере телефона.");
    }
    void store(){
        Set<String> saved=new TreeSet<>(prefs.getStringSet("links",Collections.emptySet()));
        ArrayList<String> rows=new ArrayList<>(Arrays.asList("Открыть приложение телефона","Добавить адрес каталога","Главный экран Android"));
        rows.addAll(saved);
        menu("Приложения и ссылки",rows.toArray(new String[0]),i->{
            if(i==0){
                PackageManager pm=getPackageManager();
                List<ResolveInfo> apps=pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER),0);
                apps.removeIf(a->!a.activityInfo.exported||getPackageName().equals(a.activityInfo.packageName));
                apps.sort(new ResolveInfo.DisplayNameComparator(pm));
                menu("Приложения телефона",apps.stream().map(a->a.loadLabel(pm).toString()).toArray(String[]::new),j->{
                    ActivityInfo a=apps.get(j).activityInfo;
                    open(Intent.makeMainActivity(new ComponentName(a.packageName,a.name)));
                });
            }else if(i==1)url(true);
            else if(i==2)open(new Intent(Settings.ACTION_HOME_SETTINGS));
            else menu(rows.get(i),new String[]{"Открыть в браузере","Убрать ссылку"},j->{
                if(j==0)open(new Intent(Intent.ACTION_VIEW,Uri.parse(rows.get(i))));
                else {saved.remove(rows.get(i));prefs.edit().putStringSet("links",saved).apply();}
            });
        });
    }
    void url(boolean catalog){
        EditText address=new EditText(this);address.setSingleLine();address.setHint("https://");
        new AlertDialog.Builder(this).setTitle(catalog?"Ссылка на сайт каталога":"Адрес страницы").setView(address)
            .setPositiveButton(catalog?"Сохранить":"Открыть",(d,i)->{
            String raw=address.getText().toString().trim();if(!raw.contains(":"))raw="https://"+raw;
            Uri u=Uri.parse(raw);
            if(!"https".equals(u.getScheme())||u.getHost()==null||u.getHost().isEmpty()||u.getUserInfo()!=null||raw.length()>1024){message("Нужен адрес HTTPS.");return;}
            if(catalog){Set<String> links=new TreeSet<>(prefs.getStringSet("links",Collections.emptySet()));links.add(raw);prefs.edit().putStringSet("links",links).apply();}
            else open(new Intent(Intent.ACTION_VIEW,u));
        }).setNegativeButton("Отмена",null).show();
    }
    void wall(Bitmap source,boolean enable){
        if(source==null)return;
        Bitmap image=android.media.ThumbnailUtils.extractThumbnail(source,120,200);
        int[] data=new int[24000];image.getPixels(data,0,120,0,0,120,200);photo(data,enable);
        if(enable)try(FileOutputStream f=openFileOutput(config,0)){image.compress(Bitmap.CompressFormat.PNG,100,f);save();}
        catch(Exception e){message("Не удалось сохранить обои.");}
    }
    boolean permission(){return checkSelfPermission("android.permission.ACCESS_COARSE_LOCATION")==0;}
    public void onRequestPermissionsResult(int code,String[] p,int[] result){if(code==15)refreshLocation(true);}
    void refreshLocation(boolean activate){
        place=null;
        boolean enabled=prefs.getBoolean("solar",false);
        if(enabled&&permission()){
            LocationManager lm=getSystemService(LocationManager.class);
            for(String name:lm.getProviders(true))try{
                Location loc=lm.getLastKnownLocation(name);
                if(loc!=null&&(place==null||loc.getTime()>place.getTime()))place=loc;
            }catch(Exception ignored){}
        }
        solar(activate);
        if(activate&&enabled&&place==null)message("Нет свежей приблизительной позиции. Пока действует расписание 07:00–20:00. Откройте карты и вернитесь в MEILIS.");
        if(activate)save();
    }
    void solar(boolean activate){
        if(place!=null&&(!permission()||Math.abs(System.currentTimeMillis()-place.getTime())>21600000))place=null;
        if(place==null){sun(-1,activate);return;}
        // NOAA fractional-year approximation. Coordinates stay in process memory.
        Calendar c=Calendar.getInstance(TimeZone.getTimeZone("UTC"));
        int minute=c.get(Calendar.HOUR_OF_DAY)*60+c.get(Calendar.MINUTE);
        double g=2*Math.PI/c.getActualMaximum(Calendar.DAY_OF_YEAR)*(c.get(Calendar.DAY_OF_YEAR)-1+minute/1440.0-.5);
        double eq=229.18*(.000075+.001868*Math.cos(g)-.032077*Math.sin(g)-.014615*Math.cos(2*g)-.040849*Math.sin(2*g));
        double d=.006918-.399912*Math.cos(g)+.070257*Math.sin(g)-.006758*Math.cos(2*g)+.000907*Math.sin(2*g)-.002697*Math.cos(3*g)+.00148*Math.sin(3*g);
        double h=Math.toRadians((minute+eq)/4+place.getLongitude()-180),lat=Math.toRadians(place.getLatitude());
        sun(Math.sin(lat)*Math.sin(d)+Math.cos(lat)*Math.cos(d)*Math.cos(h)<Math.cos(Math.toRadians(90.833))?1:0,activate);
    }
    protected void onActivityResult(int code,int result,Intent data){
        if(result==RESULT_OK&&data!=null&&data.getData()!=null)vault.result(code,data.getData());
    }
}
