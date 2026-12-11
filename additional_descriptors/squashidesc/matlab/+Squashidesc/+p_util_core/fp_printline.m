function fp_printline( desc_s, icmp, file_name_k, fid_csv, fid_txt, name_kc )
      
  %%  fp_printline( desc_s, icmp, file_name_k, fid_csv, fid_txt, name_kc )
  %   
  %   Print as line of descriptors to the .csv and .txt files.
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash = bourache.f_import( @Squashidesc );   
  squash_ucore = squash.p_util_core; 
  
  fprintf( '%s\n', bourache.f_fileparts(file_name_k,'n')  ); 

  [ csv_desc_k, txt_desc_k, prnt_desc_k ] ...
      = squash_ucore.fp_printdesc( desc_s, name_kc ); 

  fprintf( prnt_desc_k );
  fprintf( '\n' );

  fprintf( fid_csv, '"%s", %i, %s\n', file_name_k, icmp, csv_desc_k );
  fprintf( fid_txt, '"%s" %i %s\n',   file_name_k, icmp, txt_desc_k );
end
