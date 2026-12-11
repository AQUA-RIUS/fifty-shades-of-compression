function mapping = fp_domap( key_kc )

  %% mapp = fp_domap( key_kc )
  %   
  %   Do the indice mapping. 
  % 
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %       
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  mapping = containers.Map;
  for ik = 1:length( key_kc )
    mapping( key_kc{ik} ) = ik;
  end
end