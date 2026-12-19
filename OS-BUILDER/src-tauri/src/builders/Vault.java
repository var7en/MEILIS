package org.meilis.preview;

import android.app.*;
import android.content.*;
import android.graphics.*;
import android.net.Uri;
import android.provider.*;
import android.widget.*;
import java.io.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;

final class Vault {
    final Main app;
    final File dir;
    final String test="275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f";
    final Uri[] panel=new Uri[2];
    File pending;
    Vault(Main a){app=a;dir=new File(a.getFilesDir(),"quarantine");dir.mkdirs();}
    void pick(String mime,int code){
        app.startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime),code);
    }
    void defender(){
        boolean enabled=app.prefs.getBoolean("check",true);
        app.menu("Защитник · выбранные файлы",new String[]{"Проверить файл до 64 МБ","Карантин MEILIS",enabled?"Проверять при открытии · да":"Проверять при открытии · нет","Последняя проверка","Что проверяется"},i->{
            if(i==0)pick("*/*",21);
            if(i==1)quarantine();
            if(i==2){app.prefs.edit().putBoolean("check",!enabled).apply();defender();}
            if(i==3)app.message(app.prefs.getString("report","Проверок ещё нет."));
            if(i==4)app.message("MEILIS сравнивает SHA-256 с тестовым файлом EICAR и вашим карантином. Вирусной базы нет. Карантин хранит закрытую копию. Оригинал остаётся доступен вне MEILIS. Для больших файлов и внешних приложений проверка недоступна.");
        });
    }
    void quarantine(){
        String[] names=dir.list((folder,name)->name.matches("[a-f0-9]{64}"));
        if(names==null||names.length==0){app.message("Карантин пуст.");return;}
        app.menu("Копии по SHA-256",names,i->new AlertDialog.Builder(app).setTitle("Снять блокировку в MEILIS?")
            .setMessage("Закрытая копия будет удалена. Оригинал останется на месте.")
            .setNegativeButton("Отмена",null).setPositiveButton("Снять",(d,k)->{
                if(!new File(dir,names[i]).delete())error();else quarantine();
            }).show());
    }
    void error(){app.message("Не получилось обработать файл. Проверьте доступ, размер и свободное место.");}
    interface Job {void run() throws Exception;}
    void task(Job job){
        ProgressDialog progress=ProgressDialog.show(app,null,"Обрабатываем файл…",true,false);
        new Thread(()->{
            try{job.run();}catch(Exception e){app.runOnUiThread(()->{if(!app.isFinishing())error();});}
            finally{app.runOnUiThread(()->progress.dismiss());}
        }).start();
    }
    void result(int code,Uri uri){
        if(!"content".equals(uri.getScheme())){error();return;}
        if(code==26){
            File f=pending;pending=null;
            if(f==null){error();return;}
            task(()->{
                try(InputStream in=new FileInputStream(f);OutputStream out=app.getContentResolver().openOutputStream(uri,"wt")){
                    byte[] b=new byte[65536];int len;while((len=in.read(b))!=-1)out.write(b,0,len);
                }finally{f.delete();}
                app.runOnUiThread(()->app.message("Копия сохранена."));
            });return;
        }
        if(code==31||code==32){panel[code-31]=uri;panels();return;}
        if(code==22&&!app.prefs.getBoolean("check",true)){view(uri);return;}
        task(()->{
            File f=File.createTempFile("file","tmp",app.getCacheDir());
            MessageDigest md=MessageDigest.getInstance("SHA-256");
            try(InputStream in=app.getContentResolver().openInputStream(uri);FileOutputStream out=new FileOutputStream(f)){
                byte[] b=new byte[65536];int len;long total=0;
                while((len=in.read(b))!=-1){
                    if((total+=len)>64L*1024*1024){
                        f.delete();app.runOnUiThread(()->{
                            if(code!=22)app.message("Лимит этой операции — 64 МБ.");
                            else new AlertDialog.Builder(app).setMessage("Файл больше 64 МБ. Передать другому приложению без проверки?")
                                .setNegativeButton("Отмена",null).setPositiveButton("Открыть",(d,i)->view(uri)).show();
                        });return;
                    }
                    md.update(b,0,len);out.write(b,0,len);
                }
            }catch(Exception e){f.delete();throw e;}
            StringBuilder sb=new StringBuilder();for(byte b:md.digest())sb.append(String.format(Locale.ROOT,"%02x",b&255));
            String hash=sb.toString();File q=new File(dir,hash);
            boolean blocked=test.equals(hash)||q.exists();
            String report=(blocked?"Совпадение. Открытие заблокировано.":"Нет совпадений с локальным списком. Безопасность файла неизвестна.")+"\nSHA-256\n"+hash;
            app.prefs.edit().putString("report",report).apply();
            if(code==21||blocked){
                app.runOnUiThread(()->{
                    AlertDialog.Builder d=new AlertDialog.Builder(app).setMessage(report+"\nОригинал останется на месте.").setNegativeButton("Закрыть",null);
                    if(!q.exists())d.setPositiveButton("Копию в карантин",(dialog,i)->{if(!f.renameTo(q))error();});
                    d.setOnDismissListener(dialog->f.delete()).show();
                });return;
            }
            if(code==25){app.runOnUiThread(()->export(f,"application/octet-stream",name(uri)));return;}
            try{
                if(code==22)app.runOnUiThread(()->view(uri));
                if(code==24){
                    StringBuilder entries=new StringBuilder();
                    try(ZipFile zip=new ZipFile(f)){
                        Enumeration<? extends ZipEntry> e=zip.entries();
                        entries.append("В архиве "+zip.size()+" записей. Первые 100\n");
                        for(int n=0;n<100&&e.hasMoreElements();n++){
                            String name=e.nextElement().getName();entries.append(name.substring(0,Math.min(100,name.length()))+"\n");
                        }
                    }
                    app.runOnUiThread(()->app.message(entries.toString()));
                }
                if(code==14||code==23){
                    BitmapFactory.Options o=new BitmapFactory.Options();o.inJustDecodeBounds=true;
                    BitmapFactory.decodeFile(f.toString(),o);o.inJustDecodeBounds=false;o.inSampleSize=1;
                    if(o.outWidth<1||o.outHeight<1)throw new IOException();
                    while(Math.max(o.outWidth,o.outHeight)/o.inSampleSize>(code==14?512:3072))o.inSampleSize*=2;
                    Bitmap image=BitmapFactory.decodeFile(f.toString(),o);if(image==null)throw new IOException();
                    app.runOnUiThread(()->{if(code==14)app.wall(image,true);else convert(image);});
                }
            }finally{f.delete();}
        });
    }
    void export(File f,String mime,String title){
        if(pending!=null)pending.delete();pending=f;
        app.startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime).putExtra(Intent.EXTRA_TITLE,title),26);
    }
    void convert(Bitmap image){
        app.menu("Копия "+image.getWidth()+" × "+image.getHeight()+" без метаданных",new String[]{"PNG","JPEG · 95%","JPEG · 75%","WebP · 80%"},i->task(()->{
            File f=File.createTempFile("export","tmp",app.getCacheDir());
            String ext=i==0?"png":i==3?"webp":"jpeg";
            try(OutputStream out=new FileOutputStream(f)){
                if(!image.compress(i==0?Bitmap.CompressFormat.PNG:i==3?Bitmap.CompressFormat.WEBP:Bitmap.CompressFormat.JPEG,new int[]{100,95,75,80}[i],out))throw new IOException();
            }
            app.runOnUiThread(()->export(f,"image/"+ext,"MEILIS."+ext));
        }));
    }
    void view(Uri uri){
        Intent i=new Intent(Intent.ACTION_VIEW).setDataAndType(uri,app.getContentResolver().getType(uri)).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        app.open(Intent.createChooser(i,"Чем открыть"));
    }
    String name(Uri u){
        try(android.database.Cursor c=app.getContentResolver().query(u,new String[]{OpenableColumns.DISPLAY_NAME},null,null,null)){
            if(c!=null&&c.moveToFirst())return c.getString(0);
        }catch(Exception ignored){}return "Файл";
    }
    void panels(){
        LinearLayout pair=new LinearLayout(app);
        AlertDialog d=new AlertDialog.Builder(app).setTitle("Два файла").setView(pair).setNegativeButton("Назад",null).create();
        for(int k=0;k<2;k++){
            final int idx=k;Uri u=panel[k];
            LinearLayout col=new LinearLayout(app);col.setOrientation(1);pair.addView(col,new LinearLayout.LayoutParams(0,-2,1));
            for(int j=0;j<(u==null?1:3);j++){
                final int op=j;
                Button button=new Button(app);button.setText(j==0?(u==null?"Выбрать файл":name(u)):j==1?"Открыть":"Копия…");col.addView(button);
                button.setOnClickListener(v->{d.dismiss();if(op==0)pick("*/*",31+idx);else result(op==1?22:25,u);});
            }
        }d.show();
    }
    void media(){
        ArrayList<String> labels=new ArrayList<>(Arrays.asList("Все файлы","Фото","Видео","Музыка","Сохранить фото в другом формате","Содержимое ZIP","Две панели"));
        ArrayList<Intent> cameras=new ArrayList<>();
        if(app.has("android.hardware.camera.any"))for(String action:new String[]{MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA,MediaStore.INTENT_ACTION_VIDEO_CAMERA}){
            Intent i=new Intent(action);if(i.resolveActivity(app.getPackageManager())!=null){cameras.add(i);labels.add(action.equals(MediaStore.INTENT_ACTION_VIDEO_CAMERA)?"Снять видео":"Снять фото");}
        }
        app.menu("Файлы и медиа",labels.toArray(new String[0]),i->{
            if(i<4)pick(new String[]{"*/*","image/*","video/*","audio/*"}[i],22);
            else if(i==4)pick("image/*",23);
            else if(i==5)pick("*/*",24);
            else if(i==6)panels();else app.open(cameras.get(i-7));
        });
    }
}
