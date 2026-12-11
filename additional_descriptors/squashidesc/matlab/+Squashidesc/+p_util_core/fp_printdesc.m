function [ csv_desc_k, txt_desc_k, prnt_desc_k ] = fp_printdesc( desc_s, key_kc )

  %% [ csv_desc_k, txt_desc_k, prnt_desc_k ] = fp_printdesc( desc_s )
  %   
  %   Get strings to display descriptors:
  %   - in the console (with keys), 
  %   - in the csv (without key and with comma), 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %       
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  assertEqual( sort(key_kc(:)), sort(fieldnames( desc_s )) ); 
  
  csv_desc_k  = ''; 
  txt_desc_k  = ''; 
  prnt_desc_k = '';   
  for ik = 1:length(key_kc)
    key_k       = key_kc{ik};     
    csv_desc_k  = sprintf( '%s%.12f, ',      csv_desc_k,         desc_s.(key_k) ); 
    txt_desc_k  = sprintf( '%s"%.12f" ',     txt_desc_k,         desc_s.(key_k) ); 
    prnt_desc_k = sprintf( '%s%s = %.2f, ', prnt_desc_k, key_k, desc_s.(key_k) );     
  end  
  txt_desc_k(end)         = ''; 
  csv_desc_k(end-1:end)   = '';   
  prnt_desc_k(end-1:end)  = ''; 
end
